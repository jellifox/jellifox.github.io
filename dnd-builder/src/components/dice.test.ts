import { describe, expect, it } from 'vitest'
import { rollD20, rollDamage } from './dice'

describe('dice roller', () => {
  it('rollD20 returns total = roll + mod and valid nat flag', () => {
    for (let i = 0; i < 40; i++) {
      const r = rollD20('攻击命中', 5, 'attack')
      expect(r.rolls).toHaveLength(1)
      expect(r.rolls[0]).toBeGreaterThanOrEqual(1)
      expect(r.rolls[0]).toBeLessThanOrEqual(20)
      expect(r.total).toBe(r.rolls[0] + 5)
      if (r.rolls[0] === 20) expect(r.nat).toBe(20)
      else if (r.rolls[0] === 1) expect(r.nat).toBe(1)
      else expect(r.nat).toBeNull()
    }
  })

  it('rollDamage parses NdM + mod and flat damage accurately', () => {
    const r = rollDamage('巨剑伤害', '2d6', 4, '挥砍')
    expect(r.rolls).toHaveLength(2)
    expect(r.total).toBe(r.rolls[0] + r.rolls[1] + 4)
    expect(r.damageType).toBe('挥砍')

    const flat = rollDamage('吹箭筒', '1', 2, '穿刺')
    expect(flat.rolls).toEqual([1])
    expect(flat.total).toBe(3)
  })
})
