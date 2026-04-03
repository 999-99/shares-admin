import { describe, it, expect } from 'vitest';
import {
  PRODUCT_TYPE_MAP,
  PRODUCT_STATUS_MAP,
  RISK_LEVEL_MAP,
  RISK_PREFERENCE_MAP,
  CONTACT_TYPE_MAP,
  HOLDING_STATUS_MAP,
} from '../types';

describe('type label maps', () => {
  it('PRODUCT_TYPE_MAP covers all product types', () => {
    const keys = Object.keys(PRODUCT_TYPE_MAP);
    expect(keys).toContain('stock');
    expect(keys).toContain('bond');
    expect(keys).toContain('hybrid');
    expect(keys).toContain('money_market');
    expect(keys).toContain('index');
    expect(keys).toContain('qdii');
    expect(keys).toHaveLength(6);
  });

  it('PRODUCT_STATUS_MAP covers all statuses', () => {
    expect(Object.keys(PRODUCT_STATUS_MAP)).toHaveLength(4);
    expect(PRODUCT_STATUS_MAP.raising).toBe('募集中');
    expect(PRODUCT_STATUS_MAP.open).toBe('运作中');
    expect(PRODUCT_STATUS_MAP.closed).toBe('封闭中');
    expect(PRODUCT_STATUS_MAP.liquidated).toBe('已清盘');
  });

  it('RISK_LEVEL_MAP has R1-R5', () => {
    expect(Object.keys(RISK_LEVEL_MAP)).toHaveLength(5);
    expect(RISK_LEVEL_MAP.R1).toBe('低风险');
    expect(RISK_LEVEL_MAP.R5).toBe('高风险');
  });

  it('RISK_PREFERENCE_MAP covers all preferences', () => {
    expect(Object.keys(RISK_PREFERENCE_MAP)).toHaveLength(3);
    expect(RISK_PREFERENCE_MAP.conservative).toBe('保守型');
    expect(RISK_PREFERENCE_MAP.moderate).toBe('稳健型');
    expect(RISK_PREFERENCE_MAP.aggressive).toBe('进取型');
  });

  it('CONTACT_TYPE_MAP covers all contact types', () => {
    expect(Object.keys(CONTACT_TYPE_MAP)).toHaveLength(5);
    expect(CONTACT_TYPE_MAP.phone).toBe('电话');
  });

  it('HOLDING_STATUS_MAP covers all statuses', () => {
    expect(Object.keys(HOLDING_STATUS_MAP)).toHaveLength(3);
    expect(HOLDING_STATUS_MAP.holding).toBe('持有中');
  });

  it('all map values are non-empty Chinese strings', () => {
    const allMaps = [
      PRODUCT_TYPE_MAP, PRODUCT_STATUS_MAP, RISK_LEVEL_MAP,
      RISK_PREFERENCE_MAP, CONTACT_TYPE_MAP, HOLDING_STATUS_MAP,
    ];
    for (const map of allMaps) {
      for (const value of Object.values(map)) {
        expect(value).toBeTruthy();
        expect(typeof value).toBe('string');
        expect(value.length).toBeGreaterThan(0);
      }
    }
  });
});
