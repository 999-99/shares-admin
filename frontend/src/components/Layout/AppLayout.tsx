import { useState } from 'react';
import { Outlet, useNavigate, useLocation } from 'react-router-dom';
import { Layout, Menu, Button, Tooltip, Dropdown, Avatar, Typography, Space } from 'antd';
import {
  DashboardOutlined,
  ShoppingOutlined,
  TeamOutlined,
  RobotOutlined,
  MenuFoldOutlined,
  MenuUnfoldOutlined,
  UserOutlined,
  LogoutOutlined,
  SettingOutlined,
  FundOutlined,
} from '@ant-design/icons';
import AgentChat from '../AgentChat/AgentChat';
import { useAgentStore } from '../../stores/agentStore';
import { useAuthStore } from '../../stores/authStore';

const { Header, Sider, Content } = Layout;
const { Text } = Typography;

const allMenuItems = [
  { key: '/', menuKey: 'dashboard', icon: <DashboardOutlined />, label: '数据概览' },
  { key: '/products', menuKey: 'products', icon: <ShoppingOutlined />, label: '产品货架' },
  { key: '/customers', menuKey: 'customers', icon: <TeamOutlined />, label: '客户管理' },
  { key: '/user-management', menuKey: 'user-management', icon: <SettingOutlined />, label: '用户管理' },
];

export default function AppLayout() {
  const [collapsed, setCollapsed] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();
  const { panelOpen, setPanelOpen } = useAgentStore();
  const { user, logout, hasMenuKey } = useAuthStore();

  const menuItems = allMenuItems
    .filter((item) => hasMenuKey(item.menuKey))
    .map(({ key, icon, label }) => ({ key, icon, label }));

  const selectedKey = allMenuItems.find(
    (item) => item.key !== '/' && location.pathname.startsWith(item.key)
  )?.key || '/';

  const userMenuItems = [
    {
      key: 'info',
      label: (
        <div style={{ padding: '4px 0' }}>
          <div style={{ fontWeight: 600 }}>{user?.display_name}</div>
          <Text type="secondary" style={{ fontSize: 12 }}>{user?.role?.description || user?.role?.name}</Text>
        </div>
      ),
      disabled: true,
    },
    { type: 'divider' as const },
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: '退出登录',
      onClick: logout,
    },
  ];

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider
        trigger={null}
        collapsible
        collapsed={collapsed}
        width={240}
        style={{
          background: 'linear-gradient(180deg, #0F172A 0%, #1E293B 100%)',
          position: 'fixed',
          left: 0,
          top: 0,
          bottom: 0,
          zIndex: 100,
          overflow: 'auto',
          boxShadow: '2px 0 8px rgba(0,0,0,0.15)',
        }}
      >
        {/* Logo */}
        <div
          style={{
            height: 64,
            display: 'flex',
            alignItems: 'center',
            justifyContent: collapsed ? 'center' : 'flex-start',
            padding: collapsed ? 0 : '0 24px',
            borderBottom: '1px solid rgba(255,255,255,0.06)',
            gap: 12,
            transition: 'padding 0.2s ease',
          }}
        >
          <div
            style={{
              width: 36,
              height: 36,
              borderRadius: 10,
              background: 'linear-gradient(135deg, #3B82F6, #1E40AF)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              flexShrink: 0,
              boxShadow: '0 4px 12px rgba(59, 130, 246, 0.3)',
            }}
          >
            <FundOutlined style={{ fontSize: 18, color: '#fff' }} />
          </div>
          {!collapsed && (
            <span
              style={{
                color: '#F1F5F9',
                fontSize: 16,
                fontWeight: 700,
                whiteSpace: 'nowrap',
                letterSpacing: 0.5,
              }}
            >
              资管销售平台
            </span>
          )}
        </div>

        {/* Menu */}
        <Menu
          mode="inline"
          selectedKeys={[selectedKey]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
          style={{
            background: 'transparent',
            borderInlineEnd: 'none',
            marginTop: 12,
            padding: '0 8px',
          }}
          theme="dark"
        />

        {/* Bottom decoration */}
        <div
          style={{
            position: 'absolute',
            bottom: 0,
            left: 0,
            right: 0,
            height: 80,
            background: 'linear-gradient(0deg, rgba(59,130,246,0.05) 0%, transparent 100%)',
            pointerEvents: 'none',
          }}
        />
      </Sider>

      <Layout
        style={{
          marginLeft: collapsed ? 80 : 240,
          transition: 'margin-left 0.25s var(--ease-out-expo)',
        }}
      >
        <Header
          style={{
            padding: '0 24px',
            background: '#fff',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            borderBottom: '1px solid #E2E8F0',
            position: 'sticky',
            top: 0,
            zIndex: 99,
            boxShadow: '0 1px 3px rgba(0,0,0,0.03)',
          }}
        >
          <Button
            type="text"
            icon={collapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
            onClick={() => setCollapsed(!collapsed)}
            style={{
              fontSize: 18,
              color: '#64748B',
              width: 44,
              height: 44,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              borderRadius: 8,
              transition: 'all 0.2s ease',
            }}
            className="header-btn"
          />
          <Space size={12}>
            <Tooltip title="AI 智能助手">
              <Button
                type={panelOpen ? 'primary' : 'default'}
                icon={<RobotOutlined />}
                onClick={() => setPanelOpen(!panelOpen)}
                style={{
                  borderRadius: 8,
                  fontWeight: 500,
                  transition: 'all 0.25s var(--ease-out-expo)',
                }}
              >
                AI 助手
              </Button>
            </Tooltip>
            <Dropdown menu={{ items: userMenuItems }} trigger={['click']} placement="bottomRight">
              <div
                style={{
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: 10,
                  padding: '6px 12px',
                  borderRadius: 8,
                  transition: 'background 0.2s ease',
                }}
                className="user-dropdown-trigger"
              >
                <Avatar
                  size={34}
                  style={{
                    background: 'linear-gradient(135deg, #3B82F6, #1E40AF)',
                    fontWeight: 600,
                    fontSize: 14,
                    boxShadow: '0 2px 8px rgba(59, 130, 246, 0.3)',
                  }}
                  icon={<UserOutlined />}
                >
                  {user?.display_name?.[0]}
                </Avatar>
                <span style={{ fontWeight: 600, color: '#334155', fontSize: 14 }}>
                  {user?.display_name}
                </span>
              </div>
            </Dropdown>
          </Space>
        </Header>

        <Content
          style={{
            margin: 24,
            minHeight: 280,
          }}
        >
          <Outlet />
        </Content>
      </Layout>

      <AgentChat />

      <style>{`
        .header-btn:hover {
          background: #F1F5F9 !important;
          color: #1E40AF !important;
        }

        .user-dropdown-trigger:hover {
          background: #F8FAFC;
        }

        .ant-layout-sider-dark .ant-menu-dark .ant-menu-item {
          margin: 4px 8px !important;
          height: 44px !important;
          line-height: 44px !important;
          border-radius: 10px !important;
          font-weight: 500;
          transition: all 0.2s ease !important;
        }

        .ant-layout-sider-dark .ant-menu-dark .ant-menu-item:hover:not(.ant-menu-item-selected) {
          background: rgba(255, 255, 255, 0.06) !important;
        }

        .ant-layout-sider-dark .ant-menu-dark .ant-menu-item-selected {
          background: linear-gradient(135deg, rgba(59, 130, 246, 0.25), rgba(30, 64, 175, 0.2)) !important;
          box-shadow: inset 3px 0 0 #3B82F6;
        }

        .ant-layout-sider-dark .ant-menu-dark .ant-menu-item-selected::after {
          display: none !important;
        }
      `}</style>
    </Layout>
  );
}
