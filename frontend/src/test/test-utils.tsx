import type { ReactElement } from 'react';
import { render, type RenderOptions } from '@testing-library/react';
import { ConfigProvider } from 'antd';
import { MemoryRouter } from 'react-router-dom';

function AllProviders({ children }: { children: React.ReactNode }) {
  return (
    <ConfigProvider>
      <MemoryRouter>
        {children}
      </MemoryRouter>
    </ConfigProvider>
  );
}

export function renderWithProviders(
  ui: ReactElement,
  options?: Omit<RenderOptions, 'wrapper'>,
) {
  return render(ui, { wrapper: AllProviders, ...options });
}

export { render };
