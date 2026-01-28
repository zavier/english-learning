/**
 * 练习 Store 单元测试
 */
import { describe, it, expect, beforeEach } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'

import { usePracticeStore } from '@/stores/practice'

describe('usePracticeStore', () => {
  let store

  beforeEach(() => {
    // 创建新的 Pinia 实例
    setActivePinia(createPinia())
    // 创建新的 store 实例
    store = usePracticeStore()
  })

  describe('状态初始化', () => {
    it('应该正确初始化状态', () => {
      expect(store.currentQuestions).toEqual([])
      expect(store.currentIndex).toBe(0)
      expect(store.answers).toEqual({})
      expect(store.isSubmitting).toBe(false)
      expect(store.results).toBeNull()
    })

    it('应该正确初始化默认设置', () => {
      expect(store.settings.direction).toBe('zh_to_en')
      expect(store.settings.topic).toBe('daily')
      expect(store.settings.difficulty).toBe('intermediate')
    })
  })

  describe('setQuestions', () => {
    it('应该设置题目列表', () => {
      const questions = [
        { id: 1, source: 'Hello', target: '你好' },
        { id: 2, source: 'World', target: '世界' }
      ]

      store.setQuestions(questions)

      expect(store.currentQuestions).toEqual(questions)
      expect(store.currentIndex).toBe(0)
    })

    it('应该重置答案和结果', () => {
      // 先设置一些状态
      store.answers = { 1: 'answer1' }
      store.results = { score: 100 }
      store.isSubmitting = true

      store.setQuestions([])

      expect(store.answers).toEqual({})
      expect(store.results).toBeNull()
      // setQuestions 不重置 isSubmitting，由 reset 处理
    })

    it('应该重置当前索引', () => {
      store.currentIndex = 5

      store.setQuestions([])

      expect(store.currentIndex).toBe(0)
    })
  })

  describe('setAnswer', () => {
    it('应该保存答案', () => {
      store.setAnswer(1, '我的答案')

      expect(store.answers[1]).toBe('我的答案')
    })

    it('应该覆盖已存在的答案', () => {
      store.setAnswer(1, '第一个答案')
      store.setAnswer(1, '修改后的答案')

      expect(store.answers[1]).toBe('修改后的答案')
    })

    it('应该支持多个题目答案', () => {
      store.setAnswer(1, '答案1')
      store.setAnswer(2, '答案2')
      store.setAnswer(3, '答案3')

      expect(store.answers).toEqual({
        1: '答案1',
        2: '答案2',
        3: '答案3'
      })
    })
  })

  describe('导航功能', () => {
    beforeEach(() => {
      store.setQuestions([
        { id: 1, source: 'Q1' },
        { id: 2, source: 'Q2' },
        { id: 3, source: 'Q3' }
      ])
    })

    describe('nextQuestion', () => {
      it('应该跳转到下一题', () => {
        store.currentIndex = 0
        store.nextQuestion()

        expect(store.currentIndex).toBe(1)
      })

      it('在最后一题时不应跳转', () => {
        store.currentIndex = 2
        store.nextQuestion()

        expect(store.currentIndex).toBe(2)
      })
    })

    describe('prevQuestion', () => {
      it('应该跳转到上一题', () => {
        store.currentIndex = 2
        store.prevQuestion()

        expect(store.currentIndex).toBe(1)
      })

      it('在第一题时不应跳转', () => {
        store.currentIndex = 0
        store.prevQuestion()

        expect(store.currentIndex).toBe(0)
      })
    })

    describe('goToQuestion', () => {
      it('应该跳转到指定题目', () => {
        store.goToQuestion(2)

        expect(store.currentIndex).toBe(2)
      })

      it('应该处理有效的索引范围', () => {
        store.goToQuestion(0)
        expect(store.currentIndex).toBe(0)

        store.goToQuestion(2)
        expect(store.currentIndex).toBe(2)
      })

      it('应该忽略无效的索引', () => {
        store.currentIndex = 1

        store.goToQuestion(-1)
        expect(store.currentIndex).toBe(1)

        store.goToQuestion(100)
        expect(store.currentIndex).toBe(1)
      })
    })
  })

  describe('updateSettings', () => {
    it('应该更新设置', () => {
      store.updateSettings({ topic: 'business' })

      expect(store.settings.topic).toBe('business')
      expect(store.settings.direction).toBe('zh_to_en') // 不变
    })

    it('应该合并多个设置', () => {
      store.updateSettings({
        topic: 'technology',
        difficulty: 'advanced'
      })

      expect(store.settings.topic).toBe('technology')
      expect(store.settings.difficulty).toBe('advanced')
      expect(store.settings.direction).toBe('zh_to_en') // 不变
    })
  })

  describe('reset', () => {
    it('应该重置所有状态', () => {
      // 设置一些状态
      store.setQuestions([{ id: 1 }])
      store.currentIndex = 5
      store.setAnswer(1, 'answer')
      store.isSubmitting = true
      store.results = { score: 100 }
      store.updateSettings({ topic: 'business' })

      // 重置
      store.reset()

      expect(store.currentQuestions).toEqual([])
      expect(store.currentIndex).toBe(0)
      expect(store.answers).toEqual({})
      expect(store.isSubmitting).toBe(false)
      expect(store.results).toBeNull()
      // reset 不重置 settings，由 setQuestions 初始化时设置默认值
      expect(store.settings.direction).toBe('zh_to_en')
    })
  })

  describe('计算属性', () => {
    describe('currentQuestion', () => {
      it('应该返回当前题目', () => {
        const questions = [
          { id: 1, source: 'Q1' },
          { id: 2, source: 'Q2' },
          { id: 3, source: 'Q3' }
        ]
        store.setQuestions(questions)
        store.currentIndex = 1

        expect(store.currentQuestion).toEqual({ id: 2, source: 'Q2' })
      })

      it('在无题目时返回 undefined', () => {
        expect(store.currentQuestion).toBeUndefined()
      })
    })

    describe('progress', () => {
      it('应该计算进度百分比', () => {
        store.setQuestions([
          { id: 1 },
          { id: 2 },
          { id: 3 },
          { id: 4 },
          { id: 5 }
        ])

        store.currentIndex = 0
        expect(store.progress).toBe(20)

        store.currentIndex = 1
        expect(store.progress).toBe(40)

        store.currentIndex = 4
        expect(store.progress).toBe(100)
      })

      it('在无题目时返回 Infinity（除以0）', () => {
        // 空数组时 (0+1)/0 = Infinity
        expect(store.progress).toBe(Infinity)
      })
    })

    describe('answeredCount', () => {
      it('应该计算已答题数量', () => {
        store.setQuestions([
          { id: 1 },
          { id: 2 },
          { id: 3 }
        ])

        expect(store.answeredCount).toBe(0)

        store.setAnswer(1, 'answer1')
        expect(store.answeredCount).toBe(1)

        store.setAnswer(3, 'answer3')
        expect(store.answeredCount).toBe(2)
      })

      it('应该去重计数', () => {
        store.setQuestions([{ id: 1 }])

        store.setAnswer(1, 'answer1')
        store.setAnswer(1, 'answer2') // 覆盖

        expect(store.answeredCount).toBe(1)
      })
    })
  })

  describe('状态持久化模拟', () => {
    it('设置应该在响应式更新', () => {
      expect(store.settings.direction).toBe('zh_to_en')

      store.settings.direction = 'en_to_zh'

      expect(store.settings.direction).toBe('en_to_zh')
    })

    it('索引变化应该触发响应式更新', () => {
      store.setQuestions([{ id: 1 }, { id: 2 }])

      expect(store.currentIndex).toBe(0)
      expect(store.currentQuestion.id).toBe(1)

      store.nextQuestion()

      expect(store.currentIndex).toBe(1)
      expect(store.currentQuestion.id).toBe(2)
    })
  })
})
