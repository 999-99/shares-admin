import { useEffect, Suspense, lazy } from 'react';
import { BrowserRouter, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { ConfigProvider, App as AntApp, Spin, theme } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import AppLayout from './components/Layout/AppLayout';
import { useAuthStore } from './stores/authStore';

const DashboardPage = lazy(() => import('./pages/Dashboard'));
const ProductsPage = lazy(() => import('./pages/Products'));
const CustomersPage = lazy(() => import('./pages/Customers'));
const CustomerDetailPage = lazy(() => import('./pages/Customers/CustomerDetail'));
const UserManagementPage = lazy(() => import('./pages/UserManagement'));
const LoginPage = lazy(() => import('./pages/Login'));

function LazyFallback() {
  return (
    <div style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', minHeight: 300 }}>
      <Spin size="large" />
    </div>
  );
}

function AuthGuard({ children }: { children: React.ReactNode }) {
  const { token, initialized } = useAuthStore();
  const location = useLocation();

  if (!initialized) {
    return (
      <div style={{ height: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#f0f2f5' }}>
        <Spin size="large" />
      </div>
    );
  }

  if (!token) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  return <>{children}</>;
}

function AdminGuard({ children }: { children: React.ReactNode }) {
  const { user } = useAuthStore();
  if (user?.role?.name !== 'admin') {
    return <Navigate to="/" replace />;
  }
  return <>{children}</>;
}

function AppInitializer({ children }: { children: React.ReactNode }) {
  const initialize = useAuthStore((s) => s.initialize);

  useEffect(() => {
    initialize();
  }, [initialize]);

  return <>{children}</>;
}

export default function App() {
  return (
    <ConfigProvider
      locale={zhCN}
      theme={{
        token: {
          colorPrimary: '#1E40AF',
          colorInfo: '#3B82F6',
          borderRadius: 6,
          colorBgContainer: '#ffffff',
          colorBgLayout: '#F8FAFC',
          colorText: '#0F172A',
          colorTextSecondary: '#64748B',
          colorBorder: '#E2E8F0',
          colorBorderSecondary: '#F1F5F9',
          fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, "Noto Sans", sans-serif',
        },
        algorithm: theme.defaultAlgorithm,
        components: {
          Card: {
            boxShadowTertiary: '0 1px 2px rgba(0,0,0,0.04)',
          },
          Table: {
            headerBg: '#F8FAFC',
            headerColor: '#334155',
            rowHoverBg: '#F8FAFC',
          },
          Button: {
            primaryShadow: 'none',
          },
        },
      }}
    >
      <AntApp>
        <BrowserRouter>
          <AppInitializer>
            <Suspense fallback={<LazyFallback />}>
              <Routes>
                <Route path="/login" element={<LoginPage />} />
                <Route element={<AuthGuard><AppLayout /></AuthGuard>}>
                  <Route path="/" element={<DashboardPage />} />
                  <Route path="/products" element={<ProductsPage />} />
                  <Route path="/customers" element={<CustomersPage />} />
                  <Route path="/customers/:id" element={<CustomerDetailPage />} />
                  <Route path="/user-management" element={<AdminGuard><UserManagementPage /></AdminGuard>} />
                </Route>
              </Routes>
            </Suspense>
          </AppInitializer>
        </BrowserRouter>
      </AntApp>
    </ConfigProvider>
  );
}
