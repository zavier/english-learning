import json
from typing import Any, Optional

from openai import AsyncOpenAI
from openai import APIError, APIConnectionError, AuthenticationError, RateLimitError

from app.core.config import settings
from app.core.exceptions import (
    ExternalServiceError,
    BusinessError,
    logger
)


class AIService:
    """
    AI 服务类

    负责与 OpenAI API 交互，生成题目和评测翻译结果。
    """

    def __init__(self) -> None:
        """初始化 AI 服务"""
        self._client: Optional[AsyncOpenAI] = None
        self._model: str = settings.openai_model

    @property
    def client(self) -> Optional[AsyncOpenAI]:
        """获取 OpenAI 客户端"""
        if self._client is None and settings.has_openai_key:
            self._client = AsyncOpenAI(
                api_key=settings.openai_api_key,
                timeout=settings.openai_timeout
            )
        return self._client

    async def generate_questions(
        self,
        direction: str,
        topic: str,
        difficulty: str,
        quantity: int = 10
    ) -> list[dict[str, Any]]:
        """
        生成翻译练习题目

        Args:
            direction: 翻译方向 ("zh_to_en" 或 "en_to_zh")
            topic: 主题
            difficulty: 难度级别
            quantity: 题目数量

        Returns:
            list[dict]: 生成的题目列表
        """
        if not self.client:
            logger.warning("OpenAI API key not configured, using mock data")
            return self._get_mock_questions(direction, topic, difficulty, quantity)

        direction_desc = "中译英" if direction == "zh_to_en" else "英译中"

        prompt = self._build_question_prompt(
            direction_desc=direction_desc,
            topic=topic,
            difficulty=difficulty,
            quantity=quantity
        )

        try:
            response = await self.client.chat.completions.create(
                model=self._model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一个专业的英语教师，擅长生成高质量的翻译练习题。"
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )

            content = response.choices[0].message.content
            if not content:
                raise ExternalServiceError(
                    message="AI 服务返回空响应",
                    service_name="openai"
                )

            questions = self._parse_questions_response(content)
            return questions[:quantity]

        except AuthenticationError as e:
            raise ExternalServiceError(
                message="OpenAI API 认证失败，请检查 API Key",
                service_name="openai",
                original_error=e
            )
        except RateLimitError as e:
            raise BusinessError(
                message="API 调用频率超限，请稍后重试",
                error_code="RATE_LIMIT_EXCEEDED",
                details={"service": "openai"}
            )
        except (APIConnectionError, APIError) as e:
            logger.warning(f"OpenAI API error: {e}, using mock data")
            return self._get_mock_questions(direction, topic, difficulty, quantity)
        except Exception as e:
            logger.error(f"Unexpected error in question generation: {e}")
            return self._get_mock_questions(direction, topic, difficulty, quantity)

    async def evaluate_translation(
        self,
        source: str,
        reference: str,
        user_translation: str
    ) -> dict[str, Any]:
        """
        评测用户翻译

        Args:
            source: 原文
            reference: 参考答案
            user_translation: 用户翻译

        Returns:
            dict: 评测结果，包含各维度分数和反馈
        """
        if not self.client:
            logger.warning("OpenAI API key not configured, using mock evaluation")
            return self._get_mock_evaluation(user_translation)

        prompt = self._build_evaluation_prompt(
            source=source,
            reference=reference,
            user_translation=user_translation
        )

        try:
            response = await self.client.chat.completions.create(
                model=self._model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一个专业的英语教师，精通中英翻译教学。"
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1500
            )

            content = response.choices[0].message.content
            if not content:
                raise ExternalServiceError(
                    message="AI 服务返回空响应",
                    service_name="openai"
                )

            evaluation = self._parse_evaluation_response(content)
            return evaluation

        except AuthenticationError as e:
            raise ExternalServiceError(
                message="OpenAI API 认证失败，请检查 API Key",
                service_name="openai",
                original_error=e
            )
        except RateLimitError as e:
            raise BusinessError(
                message="API 调用频率超限，请稍后重试",
                error_code="RATE_LIMIT_EXCEEDED",
                details={"service": "openai"}
            )
        except (APIConnectionError, APIError) as e:
            logger.warning(f"OpenAI API error: {e}, using mock evaluation")
            return self._get_mock_evaluation(user_translation)
        except Exception as e:
            logger.error(f"Unexpected error in translation evaluation: {e}")
            return self._get_mock_evaluation(user_translation)

    @staticmethod
    def _build_question_prompt(
        direction_desc: str,
        topic: str,
        difficulty: str,
        quantity: int
    ) -> str:
        """构建题目生成提示词"""
        return f"""你是一个英语教学专家。根据以下要求生成翻译练习题：
- 翻译方向：{direction_desc}
- 主题：{topic}
- 难度：{difficulty}
- 数量：{quantity}

要求：
1. 句子自然、地道，符合对应难度级别
2. 涵盖{topic}主题相关词汇
3. 返回严格的JSON格式，不要有任何其他文字

JSON格式：
{{
  "questions": [
    {{
      "source": "原文",
      "target": "译文"
    }}
  ]
}}"""

    @staticmethod
    def _build_evaluation_prompt(
        source: str,
        reference: str,
        user_translation: str
    ) -> str:
        """构建翻译评测提示词"""
        return f"""作为专业英语教师，评测以下翻译：

原文：{source}
参考答案：{reference}
用户翻译：{user_translation}

请从以下维度评分（0-100）：
1. 准确性 (0-40分)：翻译是否准确传达原文意思
2. 地道性 (0-30分)：表达是否自然、地道
3. 语法 (0-20分)：语法是否正确
4. 词汇 (0-10分)：用词是否恰当

请返回严格的JSON格式：

{{
  "accuracy": 分数,
  "fluency": 分数,
  "grammar": 分数,
  "vocabulary": 分数,
  "total_score": 总分,
  "feedback": "详细点评内容，支持HTML格式",
  "improvements": ["改进建议1", "改进建议2"]
}}"""

    @staticmethod
    def _parse_questions_response(content: str) -> list[dict[str, Any]]:
        """解析题目生成响应"""
        try:
            json_start = content.find("{")
            json_end = content.rfind("}") + 1
            if json_start == -1 or json_end <= json_start:
                return []

            json_str = content[json_start:json_end]
            data = json.loads(json_str)
            return data.get("questions", [])
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse questions response: {e}")
            return []

    @staticmethod
    def _parse_evaluation_response(content: str) -> dict[str, Any]:
        """解析评测响应"""
        try:
            json_start = content.find("{")
            json_end = content.rfind("}") + 1
            if json_start == -1 or json_end <= json_start:
                return AIService._get_default_evaluation()

            json_str = content[json_start:json_end]
            data = json.loads(json_str)

            data["feedback"] = data.get("feedback", "")
            data["improvements"] = data.get("improvements", [])

            return data
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse evaluation response: {e}")
            return AIService._get_default_evaluation()

    @staticmethod
    def _get_default_evaluation() -> dict[str, Any]:
        """获取默认评测结果"""
        return {
            "accuracy": 50,
            "fluency": 50,
            "grammar": 50,
            "vocabulary": 50,
            "total_score": 50,
            "feedback": "<p>翻译整体表达清晰，建议继续练习。</p>",
            "improvements": ["继续练习语法结构", "扩展词汇量"]
        }

    @staticmethod
    def _get_mock_questions(
        direction: str,
        topic: str,
        difficulty: str,
        quantity: int
    ) -> list[dict[str, Any]]:
        """
        生成模拟题目用于测试

        当没有配置 OpenAI API Key 或 API 调用失败时使用。
        """
        mock_questions: dict[str, dict[str, list[dict[str, str]]]] = {
            "daily": {
                "zh_to_en": [
                    {"source": "今天天气真好，我们去散步吧。", "target": "The weather is great today. Let's go for a walk."},
                    {"source": "我每天早上喝一杯咖啡。", "target": "I drink a cup of coffee every morning."},
                    {"source": "你最近怎么样？", "target": "How have you been lately?"},
                    {"source": "周末你打算做什么？", "target": "What are you going to do this weekend?"},
                    {"source": "我喜欢在公园里跑步。", "target": "I enjoy running in the park."},
                ],
                "en_to_zh": [
                    {"source": "I had a wonderful weekend with my family.", "target": "我和家人度过了美好的周末。"},
                    {"source": "Can you help me with this problem?", "target": "你能帮我解决这个问题吗？"},
                    {"source": "The restaurant was fully booked.", "target": "那家餐厅已经订满了。"},
                    {"source": "She enjoys reading books in her free time.", "target": "她喜欢在空闲时间读书。"},
                    {"source": "The movie starts at 7 PM.", "target": "电影晚上7点开始。"},
                ]
            },
            "business": {
                "zh_to_en": [
                    {"source": "我们需要讨论一下合同细节。", "target": "We need to discuss the contract details."},
                    {"source": "这个报价有效期为30天。", "target": "This quote is valid for 30 days."},
                    {"source": "请查看附件中的季度报告。", "target": "Please review the attached quarterly report."},
                    {"source": "我们期待您的尽快回复。", "target": "We look forward to your prompt reply."},
                    {"source": "会议定于下周三上午10点。", "target": "The meeting is scheduled for next Wednesday at 10 AM."},
                ],
                "en_to_zh": [
                    {"source": "We're looking forward to your prompt reply.", "target": "期待您的尽快回复。"},
                    {"source": "Please find attached the quarterly report.", "target": "请查附件中的季度报告。"},
                    {"source": "The proposal needs to be reviewed by the board.", "target": "该提案需要董事会审查。"},
                    {"source": "Our team is working on the new product launch.", "target": "我们的团队正在筹备新产品发布。"},
                    {"source": "The budget was approved for the next fiscal year.", "target": "下一个财年的预算已获批准。"},
                ]
            },
            "technology": {
                "zh_to_en": [
                    {"source": "人工智能正在改变我们的生活方式。", "target": "Artificial intelligence is changing our way of life."},
                    {"source": "这款新软件具有强大的数据分析功能。", "target": "This new software has powerful data analysis capabilities."},
                    {"source": "云计算让数据存储变得更加便捷。", "target": "Cloud computing makes data storage more convenient."},
                    {"source": "机器学习算法可以从数据中学习。", "target": "Machine learning algorithms can learn from data."},
                    {"source": "网络安全是一个日益重要的问题。", "target": "Cybersecurity is an increasingly important issue."},
                ],
                "en_to_zh": [
                    {"source": "Machine learning models require large datasets.", "target": "机器学习模型需要大量数据集。"},
                    {"source": "The cloud infrastructure provides scalable resources.", "target": "云基础设施提供可扩展的资源。"},
                    {"source": "Cybersecurity threats are constantly evolving.", "target": "网络安全威胁在不断演变。"},
                    {"source": "The API allows integration with other systems.", "target": "该API允许与其他系统集成。"},
                    {"source": "Data encryption ensures privacy and security.", "target": "数据加密确保隐私和安全。"},
                ]
            },
            "travel": {
                "zh_to_en": [
                    {"source": "我计划下个月去日本旅游。", "target": "I plan to travel to Japan next month."},
                    {"source": "请帮我预订一张飞往北京的机票。", "target": "Please help me book a flight to Beijing."},
                    {"source": "这家酒店离火车站很近。", "target": "This hotel is very close to the train station."},
                    {"source": "护照有效期需要至少6个月。", "target": "The passport needs to be valid for at least 6 months."},
                    {"source": "旅行保险可以提供额外保障。", "target": "Travel insurance can provide additional protection."},
                ],
                "en_to_zh": [
                    {"source": "The flight was delayed due to bad weather.", "target": "由于天气原因，航班延误了。"},
                    {"source": "Please have your passport ready for inspection.", "target": "请准备好护照以备检查。"},
                    {"source": "The hotel offers complimentary breakfast.", "target": "酒店提供免费早餐。"},
                    {"source": "Tourist attractions are usually crowded on weekends.", "target": "旅游景点周末通常很拥挤。"},
                    {"source": "It's recommended to book in advance during peak season.", "target": "建议在旺季提前预订。"},
                ]
            },
            "mixed": {
                "zh_to_en": [
                    {"source": "学习一门新语言需要持续努力。", "target": "Learning a new language requires consistent effort."},
                    {"source": "阅读是扩大词汇量的好方法。", "target": "Reading is a great way to expand your vocabulary."},
                    {"source": "练习口语能提高你的自信心。", "target": "Practicing speaking builds your confidence."},
                ],
                "en_to_zh": [
                    {"source": "Practice makes perfect.", "target": "熟能生巧。"},
                    {"source": "Every mistake is a learning opportunity.", "target": "每个错误都是学习的机会。"},
                    {"source": "Consistency is key to language learning.", "target": "坚持是语言学习的关键。"},
                ]
            }
        }

        topic_questions = mock_questions.get(topic, mock_questions["daily"])
        direction_key = "zh_to_en" if direction == "zh_to_en" else "en_to_zh"
        questions = topic_questions.get(direction_key, topic_questions["zh_to_en"])

        return questions[:quantity]

    @staticmethod
    def _get_mock_evaluation(user_translation: str) -> dict[str, Any]:
        """
        生成模拟评测结果用于测试

        当没有配置 OpenAI API Key 或 API 调用失败时使用。
        """
        score_base = 70
        score_variation = hash(user_translation) % 30
        total_score = score_base + score_variation

        return {
            "accuracy": int(total_score * 0.4),
            "fluency": int(total_score * 0.3),
            "grammar": int(total_score * 0.2),
            "vocabulary": int(total_score * 0.1),
            "total_score": total_score,
            "feedback": (
                f"<p>您的翻译整体表达清晰，<strong>得分为 {total_score} 分</strong>。</p>"
                f"<p>建议：可以尝试使用更地道的表达方式，让句子更加自然流畅。</p>"
            ),
            "improvements": ["注意时态使用", "尝试使用更丰富的词汇", "多练习固定搭配"]
        }


ai_service = AIService()
