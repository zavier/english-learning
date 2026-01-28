"""
难度自适应服务
使用 ELO 评分系统动态调整用户能力等级和题目难度
"""


class DifficultyService:
    # ELO 分数对应等级
    LEVEL_THRESHOLDS = {
        0: "beginner",       # 0-999: 初级
        1000: "intermediate", # 1000-1599: 中级
        1600: "advanced",    # 1600+: 高级
    }

    # 难度系数 (用于调整评分标准)
    DIFFICULTY_FACTOR = {
        "beginner": 0.8,
        "intermediate": 1.0,
        "advanced": 1.2
    }

    def __init__(self):
        self.k_factor = 32  # ELO 调整系数

    def get_level_from_elo(self, elo: int) -> str:
        """根据 ELO 分数确定等级"""
        for threshold, level in sorted(self.LEVEL_THRESHOLDS.items(), reverse=True):
            if elo >= threshold:
                return level
        return "beginner"

    def get_level_threshold(self, level: str) -> tuple:
        """获取等级的分数范围"""
        levels = {
            "beginner": (0, 999),
            "intermediate": (1000, 1599),
            "advanced": (1600, 3000)
        }
        return levels.get(level, (0, 999))

    def calculate_new_elo(
        self,
        current_elo: int,
        question_difficulty: str,
        score: float,
        is_correct: bool
    ) -> int:
        """
        计算新的 ELO 分数

        Args:
            current_elo: 当前 ELO
            question_difficulty: 题目难度
            score: 得分率 (0-1)
            is_correct: 是否正确

        Returns:
            新的 ELO 分数
        """
        # 计算预期得分率
        level = self.get_level_from_elo(current_elo)
        level_threshold = self.get_level_threshold(level)
        level_mid = (level_threshold[0] + level_threshold[1]) / 2

        # 根据难度调整预期
        factor = self.DIFFICULTY_FACTOR.get(question_difficulty, 1.0)
        expected_score = 0.5 + (current_elo - level_mid) * 0.0005 * factor
        expected_score = max(0.2, min(0.8, expected_score))

        # 根据得分计算实际分数变化
        if is_correct:
            actual_score = 1.0
        else:
            actual_score = score

        # ELO 调整公式
        elo_change = self.k_factor * (actual_score - expected_score)

        # 限制单次最大变化
        elo_change = max(-50, min(50, elo_change))

        return max(100, min(3000, int(current_elo + elo_change)))

    def adjust_difficulty(
        self,
        recent_scores: list,
        window: int = 5
    ) -> str:
        """
        根据最近表现调整推荐难度

        Args:
            recent_scores: 最近几次得分 (0-1)
            window: 考虑最近几次

        Returns:
            推荐的难度级别
        """
        if len(recent_scores) < window:
            return "intermediate"  # 默认中级

        recent = recent_scores[-window:]
        avg_score = sum(recent) / len(recent)

        if avg_score >= 0.8:
            return "advanced"  # 连续高分，提升难度
        elif avg_score >= 0.6:
            return "intermediate"  # 保持当前难度
        else:
            return "beginner"  # 连续低分，降低难度

    def get_question_difficulty(self, elo: int) -> str:
        """
        根据用户 ELO 推荐合适的题目难度
        """
        if elo < 800:
            return "beginner"
        elif elo < 1400:
            return "intermediate"
        else:
            return "advanced"

    def generate_level_test_questions(self, target_count: int = 15) -> list:
        """
        生成定级测试题目（混合难度）

        按比例分配不同难度的题目：
        - 初级: 4题
        - 中级: 6题
        - 高级: 5题
        """
        distribution = {
            "beginner": 4,
            "intermediate": 6,
            "advanced": 5
        }

        questions = []
        for difficulty, count in distribution.items():
            questions.extend([difficulty] * count)

        return questions[:target_count]


difficulty_service = DifficultyService()
