import { useRef, useCallback } from 'react';

export function useDebouncedCallback<T extends (...args: never[]) => void>(
  fn: T,
  delay = 400
): (...args: Parameters<T>) => void {
  const timer = useRef<ReturnType<typeof setTimeout>>(undefined);

  return useCallback(
    (...args: Parameters<T>) => {
      clearTimeout(timer.current);
      timer.current = setTimeout(() => fn(...args), delay);
    },
    [fn, delay]
  );
}
