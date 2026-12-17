// Lưu trên máy (AsyncStorage): ô nhập gần nhất của từng máy tính, yêu thích, lịch sử, Pro.
import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';

const KEY = 'al-maytinh-v1';
export const TRIAL_DAYS = 7;
export const FREE_HISTORY = 5;
const EMPTY = { inputs: {}, fav: ['luong', 'dien', 'vay', 'chia'], history: [], settings: { pro: false, trialUntil: 0, trialUsed: false } };
const Ctx = createContext(null);

export function StoreProvider({ children }) {
  const [data, setData] = useState(null);
  const timer = useRef(null);
  useEffect(() => {
    AsyncStorage.getItem(KEY).then((s) => {
      let d = EMPTY; try { if (s) d = { ...EMPTY, ...JSON.parse(s) }; } catch {}
      setData(d);
    });
  }, []);
  const update = useCallback((fn) => setData((d) => {
    const n = fn(d);
    clearTimeout(timer.current);
    timer.current = setTimeout(() => AsyncStorage.setItem(KEY, JSON.stringify(n)).catch(() => {}), 300);
    return n;
  }), []);
  if (!data) return <Ctx.Provider value={null}>{children}</Ctx.Provider>;
  const s = data.settings;
  const isPro = s.pro || s.trialUntil > Date.now();
  const api = {
    data, isPro,
    setInput: (tool, v) => update((d) => ({ ...d, inputs: { ...d.inputs, [tool]: { ...(d.inputs[tool] || {}), ...v } } })),
    toggleFav: (id) => update((d) => ({ ...d, fav: d.fav.includes(id) ? d.fav.filter((x) => x !== id) : [...d.fav, id] })),
    addHistory: (h) => update((d) => {
      const list = [{ ...h, id: Date.now().toString(36), at: Date.now() }, ...d.history];
      return { ...d, history: list.slice(0, isPro ? 500 : FREE_HISTORY) };
    }),
    delHistory: (id) => update((d) => ({ ...d, history: id ? d.history.filter((x) => x.id !== id) : [] })),
    startTrial: () => update((d) => ({ ...d, settings: { ...d.settings, trialUsed: true, trialUntil: Date.now() + TRIAL_DAYS * 864e5 } })),
    resetAll: () => update(() => EMPTY),
  };
  return <Ctx.Provider value={api}>{children}</Ctx.Provider>;
}
export const useStore = () => useContext(Ctx);

// Ô nhập của một máy tính, nhớ giá trị lần trước
export function useInputs(tool, defaults) {
  const st = useStore();
  const v = { ...defaults, ...(st?.data.inputs[tool] || {}) };
  return [v, (patch) => st.setInput(tool, patch)];
}
