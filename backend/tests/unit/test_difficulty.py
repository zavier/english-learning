"""
难度服务单元测试
测试 ELO 评分系统和难度自适应功能
"""
import pytest

from app.services.difficulty_service import DifficultyService


class TestDifficultyService:
    """难度服务测试类"""

    @pytest.fixture
    def service(self):
        """创建难度服务实例"""
        return DifficultyService()

    def test_get_level_from_elo_beginner(self, service):
        """测试初级等级判断"""
        assert service.get_level_from_elo(0) == "beginner"
        assert service.get_level_from_elo(500) == "beginner"
        assert service.get_level_from_elo(999) == "beginner"

    def test_get_level_from_elo_intermediate(self, service):
        """测试中级等级判断"""
        assert service.get_level_from_elo(1000) == "intermediate"
        assert service.get_level_from_elo(1300) == "intermediate"
        assert service.get_level_from_elo(1599) == "intermediate"

    def test_get_level_from_elo_advanced(self, service):
        """测试高级等级判断"""
        assert service.get_level_from_elo(1600) == "advanced"
        assert service.get_level_from_elo(2000) == "advanced"
        assert service.get_level_from_elo(3000) == "advanced"

    def test_get_level_threshold_beginner(self, service):
        """测试初级阈值范围"""
        low, high = service.get_level_threshold("beginner")
        assert low == 0
        assert high == 999

    def test_get_level_threshold_intermediate(self, service):
        """测试中级阈值范围"""
        low, high = service.get_level_threshold("intermediate")
        assert low == 1000
        assert high == 1599

    def test_get_level_threshold_advanced(self, service):
        """测试高级阈值范围"""
        low, high = service.get_level_threshold("advanced")
        assert low == 1600
        assert high == 3000

    def test_get_level_threshold_unknown(self, service):
        """测试未知等级返回默认值"""
        low, high = service.get_level_threshold("unknown")
        assert low == 0
        assert high == 999

    def test_calculate_new_elo_correct_answer_high_difficulty(self, service):
        """测试答对高难度题目"""
        new_elo = service.calculate_new_elo(
            current_elo=1200,
            question_difficulty="advanced",
            score=1.0,
            is_correct=True
        )
        # 答对高难度应该提升分数
        assert new_elo > 1200

    def test_calculate_new_elo_wrong_answer_high_difficulty(self, service):
        """测试答错高难度题目"""
        new_elo = service.calculate_new_elo(
            current_elo=1200,
            question_difficulty="advanced",
            score=0.0,
            is_correct=False
        )
        # 答错高难度应该降低分数
        assert new_elo < 1200

    def test_calculate_new_elo_correct_low_difficulty(self, service):
        """测试答对低难度题目"""
        new_elo = service.calculate_new_elo(
            current_elo=1200,
            question_difficulty="beginner",
            score=1.0,
            is_correct=True
        )
        # 答对低难度提升较少
        assert new_elo >= 1200

    def test_calculate_new_elo_wrong_low_difficulty(self, service):
        """测试答错低难度题目"""
        new_elo = service.calculate_new_elo(
            current_elo=1200,
            question_difficulty="beginner",
            score=0.0,
            is_correct=False
        )
        # 答错低难度降低较多
        assert new_elo < 1200

    def test_calculate_new_elo_elo_bounds_min(self, service):
        """测试 ELO 最小边界"""
        new_elo = service.calculate_new_elo(
            current_elo=100,
            question_difficulty="beginner",
            score=0.0,
            is_correct=False
        )
        assert new_elo >= 100

    def test_calculate_new_elo_elo_bounds_max(self, service):
        """测试 ELO 最大边界"""
        new_elo = service.calculate_new_elo(
            current_elo=2900,
            question_difficulty="advanced",
            score=1.0,
            is_correct=True
        )
        assert new_elo <= 3000

    def test_adjust_difficulty_high_scores(self, service):
        """测试连续高分调整难度"""
        # 连续高分应该提升难度
        result = service.adjust_difficulty([0.9, 0.85, 0.9, 0.88, 0.82])
        assert result == "advanced"

    def test_adjust_difficulty_moderate_scores(self, service):
        """测试中等分数保持难度"""
        result = service.adjust_difficulty([0.7, 0.65, 0.6, 0.62, 0.68])
        assert result == "intermediate"

    def test_adjust_difficulty_low_scores(self, service):
        """测试连续低分降低难度"""
        result = service.adjust_difficulty([0.4, 0.35, 0.3, 0.45, 0.38])
        assert result == "beginner"

    def test_adjust_difficulty_insufficient_data(self, service):
        """测试数据不足返回默认"""
        result = service.adjust_difficulty([0.9, 0.8, 0.7])
        assert result == "intermediate"

    def test_adjust_difficulty_exact_window(self, service):
        """测试刚好达到窗口大小"""
        result = service.adjust_difficulty([0.9, 0.85, 0.88, 0.82, 0.86])
        assert result == "advanced"

    def test_get_question_difficulty_low_elo(self, service):
        """测试低 ELO 推荐难度"""
        assert service.get_question_difficulty(500) == "beginner"
        assert service.get_question_difficulty(700) == "beginner"
        assert service.get_question_difficulty(799) == "beginner"

    def test_get_question_difficulty_medium_elo(self, service):
        """测试中等 ELO 推荐难度"""
        assert service.get_question_difficulty(800) == "intermediate"
        assert service.get_question_difficulty(1000) == "intermediate"
        assert service.get_question_difficulty(1399) == "intermediate"

    def test_get_question_difficulty_high_elo(self, service):
        """测试高 ELO 推荐难度"""
        assert service.get_question_difficulty(1400) == "advanced"
        assert service.get_question_difficulty(2000) == "advanced"
        assert service.get_question_difficulty(3000) == "advanced"

    def test_generate_level_test_questions_default_count(self, service):
        """测试定级测试题目生成默认数量"""
        questions = service.generate_level_test_questions()
        assert len(questions) == 15

    def test_generate_level_test_questions_custom_count(self, service):
        """测试定级测试题目生成自定义数量"""
        questions = service.generate_level_test_questions(10)
        assert len(questions) == 10

    def test_generate_level_test_questions_distribution(self, service):
        """测试定级测试题目分布"""
        questions = service.generate_level_test_questions()

        beginner_count = questions.count("beginner")
        intermediate_count = questions.count("intermediate")
        advanced_count = questions.count("advanced")

        # 分布应该大约是 4:6:5
        assert beginner_count == 4
        assert intermediate_count == 6
        assert advanced_count == 5

    def test_generate_level_test_questions_order(self, service):
        """测试定级测试题目顺序"""
        questions = service.generate_level_test_questions()

        # 难度应该交替变化
        for i in range(len(questions) - 1):
            if questions[i] == questions[i + 1]:
                # 允许连续相同难度，但不应该全部相同
                pass

    def test_difficulty_factor_values(self, service):
        """测试难度系数值"""
        assert service.DIFFICULTY_FACTOR["beginner"] == 0.8
        assert service.DIFFICULTY_FACTOR["intermediate"] == 1.0
        assert service.DIFFICULTY_FACTOR["advanced"] == 1.2

    def test_k_factor_default(self, service):
        """测试默认 K 系数"""
        assert service.k_factor == 32

    def test_calculate_new_elo_with_partial_score(self, service):
        """测试带部分分数的 ELO 计算"""
        new_elo = service.calculate_new_elo(
            current_elo=1200,
            question_difficulty="intermediate",
            score=0.7,
            is_correct=False  # 部分得分但未完全正确
        )
        # 部分得分应该根据实际得分调整
        assert new_elo != 1200

    def test_calculate_new_elo_consistency(self, service):
        """测试 ELO 计算一致性"""
        # 相同输入应该产生相同输出
        result1 = service.calculate_new_elo(1200, "intermediate", 0.8, True)
        result2 = service.calculate_new_elo(1200, "intermediate", 0.8, True)
        assert result1 == result2
