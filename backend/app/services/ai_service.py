from openai import AsyncOpenAI
from app.core.config import settings
from typing import List, Dict
import json


class AIService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None
        self.model = settings.openai_model

    async def generate_questions(
        self,
        direction: str,
        topic: str,
        difficulty: str,
        quantity: int = 10
    ) -> List[Dict]:
        """生成翻译练习题目"""

        if not self.client:
            # Return mock data for testing without API key
            return self._get_mock_questions(direction, topic, difficulty, quantity)

        direction_desc = "中译英" if direction == "zh_to_en" else "英译中"

        prompt = f"""
你是一个英语教学专家。根据以下要求生成翻译练习题：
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
}}
"""

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个专业的英语教师，擅长生成高质量的翻译练习题。"},
                    {"role": "user", content: prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )

            content = response.choices[0].message.content
            # Parse JSON from response
            data = json.loads(content)
            return data.get("questions", [])

        except Exception as e:
            print(f"AI generation error: {e}")
            return self._get_mock_questions(direction, topic, difficulty, quantity)

    async def evaluate_translation(
        self,
        source: str,
        reference: str,
        user_translation: str
    ) -> Dict:
        """评测用户翻译"""

        if not self.client:
            return self._get_mock_evaluation(user_translation)

        prompt = f"""
作为专业英语教师，评测以下翻译：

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
}}
"""

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个专业的英语教师，精通中英翻译教学。"},
                    {"role": "user", content: prompt}
                ],
                temperature=0.3,
                max_tokens=1500
            )

            content = response.choices[0].message.content
            data = json.loads(content)
            data["feedback"] = data.get("feedback", "")
            return data

        except Exception as e:
            print(f"AI evaluation error: {e}")
            return self._get_mock_evaluation(user_translation)

    def _get_mock_questions(self, direction: str, topic: str, difficulty: str, quantity: int) -> List[Dict]:
        """生成模拟题目用于测试"""
        mock_questions = {
            "daily": {
                "zh_to_en": [
                    {"source": "今天天气真好，我们去散步吧。", "target": "The weather is great today. Let's go for a walk."},
                    {"source": "我每天早上喝一杯咖啡。", "target": "I drink a cup of coffee every morning."},
                    {"source": "你最近怎么样？", "target": "How have you been lately?"},
                ],
                "en_to_zh": [
                    {"source": "I had a wonderful weekend with my family.", "target": "我和家人度过了美好的周末。"},
                    {"source": "Can you help me with this problem?", "target": "你能帮我解决这个问题吗？"},
                    {"source": "The restaurant was fully booked.", "target": "那家餐厅已经订满了。"},
                ]
            },
            "business": {
                "zh_to_en": [
                    {"source": "我们需要讨论一下合同细节。", "target": "We need to discuss the contract details."},
                    {"source": "这个报价有效期为30天。", "target": "This quote is valid for 30 days."},
                ],
                "en_to_zh": [
                    {"source": "We're looking forward to your prompt reply.", "target": "期待您的尽快回复。"},
                    {"source": "Please find attached the quarterly report.", "target": "请查附件中的季度报告。"},
                ]
            }
        }

        topic_questions = mock_questions.get(topic, mock_questions["daily"])
        direction_key = "zh_to_en" if direction == "zh_to_en" else "en_to_zh"
        questions = topic_questions.get(direction_key, topic_questions["zh_to_en"])

        return questions[:quantity]

    def _get_mock_evaluation(self, user_translation: str) -> Dict:
        """生成模拟评测结果用于测试"""
        score = 70 + hash(user_translation) % 30

        return {
            "accuracy": int(score * 0.4),
            "fluency": int(score * 0.3),
            "grammar": int(score * 0.2),
            "vocabulary": int(score * 0.1),
            "total_score": score,
            "feedback": f"<p>您的翻译整体表达清晰，<strong>得分为 {score} 分</strong>。</p>"
                       f"<p>建议：可以尝试使用更地道的表达方式，让句子更加自然流畅。</p>",
            "improvements": ["注意时态使用", "尝试使用更丰富的词汇"]
        }


ai_service = AIService()
