import { useEffect, useState, useRef } from 'react';
import { Row, Col, Card, Typography } from 'antd';
import {
  ShoppingOutlined,
  TeamOutlined,
  FundOutlined,
  RiseOutlined,
  WalletOutlined,
} from '@ant-design/icons';
import { Pie, Bar, Line, Area } from '@ant-design/charts';
import { dashboardService } from '../../services/dashboardService';
import { DashboardSkeleton } from '../../components/Skeleton';
import type { DashboardStats } from '../../types';

const { Title } = Typography;

const kpiConfigs = [
  {
    key: 'total_products',
    title: '产品总数',
    suffix: '只',
    icon: <ShoppingOutlined />,
    color: '#1E40AF',
    bg: '#EFF6FF',
  },
  {
    key: 'active_products',
    title: '在售产品',
    suffix: '只',
    icon: <RiseOutlined />,
    color: '#059669',
    bg: '#ECFDF5',
  },
  {
    key: 'total_customers',
    title: '客户总数',
    suffix: '位',
    icon: <TeamOutlined />,
    color: '#7C3AED',
    bg: '#F5F3FF',
  },
  {
    key: 'total_aum',
    title: '管理总规模',
    suffix: '万',
    icon: <FundOutlined />,
    color: '#D97706',
    bg: '#FFFBEB',
    format: (v: number) => v >= 10000 ? `${(v / 10000).toFixed(1)}亿` : `${v.toLocaleString()}万`,
  },
  {
    key: 'total_holdings_amount',
    title: '持仓总额',
    suffix: '万',
    icon: <WalletOutlined />,
    color: '#DC2626',
    bg: '#FEF2F2',
    format: (v: number) => `${v.toLocaleString()}万`,
  },
];

const chartColors = ['#1E40AF', '#3B82F6', '#60A5FA', '#93C5FD', '#BFDBFE', '#7C3AED', '#A78BFA', '#059669', '#34D399'];

// Chart animation config
const chartAnimation = {
  appear: {
    animation: 'wave-in',
    duration: 800,
  },
};

export default function DashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);
  const [animatedKPIs, setAnimatedKPIs] = useState<string[]>([]);
  const kpiRefs = useRef<HTMLDivElement[]>([]);

  useEffect(() => {
    dashboardService
      .getStats()
      .then(setStats)
      .catch(() => setError(true))
      .finally(() => setLoading(false));
  }, []);

  // Animate KPIs with stagger effect
  useEffect(() => {
    if (!loading && stats) {
      kpiConfigs.forEach((kpi, index) => {
        setTimeout(() => {
          setAnimatedKPIs(prev => [...prev, kpi.key]);
        }, index * 80);
      });
    }
  }, [loading, stats]);

  if (loading) {
    return <DashboardSkeleton kpiCount={5} />;
  }

  if (error || !stats) {
    return (
      <div className="page-transition" style={{ textAlign: 'center', padding: 120 }}>
        <Typography.Text type="danger">数据加载失败，请检查后端服务是否运行。</Typography.Text>
      </div>
    );
  }

  return (
    <div className="page-transition">
      <Title level={4} style={{ marginTop: 0, marginBottom: 20, fontWeight: 700, color: '#0F172A' }}>
        数据概览
      </Title>

      {/* KPI Cards */}
      <div style={{ display: 'flex', gap: 16, marginBottom: 24, flexWrap: 'wrap' }}>
        {kpiConfigs.map((kpi, index) => {
          const value = stats[kpi.key as keyof DashboardStats] as number;
          const display = kpi.format ? kpi.format(value) : `${value}${kpi.suffix}`;
          const isAnimated = animatedKPIs.includes(kpi.key);

          return (
            <div
              key={kpi.key}
              ref={el => { if (el) kpiRefs.current[index] = el; }}
              className="kpi-card"
              style={{
                flex: '1 1 0',
                minWidth: 170,
                background: '#fff',
                borderRadius: 12,
                padding: '20px 20px',
                border: '1px solid #E2E8F0',
                display: 'flex',
                alignItems: 'center',
                gap: 16,
                opacity: isAnimated ? 1 : 0,
                transform: isAnimated ? 'translateY(0)' : 'translateY(20px)',
                transition: 'opacity 0.4s var(--ease-out-expo), transform 0.4s var(--ease-out-expo)',
              }}
            >
              <div
                className="kpi-icon"
                style={{
                  width: 52,
                  height: 52,
                  borderRadius: 12,
                  background: kpi.bg,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: 24,
                  color: kpi.color,
                  flexShrink: 0,
                }}
              >
                {kpi.icon}
              </div>
              <div>
                <div style={{ fontSize: 13, color: '#64748B', marginBottom: 4 }}>{kpi.title}</div>
                <div style={{ fontSize: 26, fontWeight: 700, color: '#0F172A', lineHeight: 1.2 }}>
                  {display}
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* NAV Trends + AUM Growth */}
      <Row gutter={[16, 16]} style={{ marginBottom: 16 }}>
        <Col xs={24} lg={14}>
          <Card
            title="产品净值走势（近18个月）"
            styles={{ body: { padding: '12px 16px' } }}
            className="card-animated"
            style={{ animationDelay: '100ms' }}
          >
            {stats.nav_trends.length > 0 ? (
              <Line
                data={stats.nav_trends}
                xField="month"
                yField="nav"
                colorField="product"
                smooth
                axis={{
                  y: { title: '净值' },
                }}
                tooltip={{
                  items: [{ field: 'nav', name: '净值', valueFormatter: (v: number) => v.toFixed(4) }],
                }}
                scale={{ color: { range: chartColors } }}
                height={340}
                animate={chartAnimation}
              />
            ) : (
              <div style={{ textAlign: 'center', padding: 60, color: '#94A3B8' }}>暂无净值历史数据</div>
            )}
          </Card>
        </Col>
        <Col xs={24} lg={10}>
          <Card
            title="AUM 规模趋势"
            styles={{ body: { padding: '12px 16px' } }}
            className="card-animated"
            style={{ animationDelay: '150ms' }}
          >
            {stats.aum_monthly.length > 0 ? (
              <Area
                data={stats.aum_monthly}
                xField="month"
                yField="aum"
                style={{
                  fill: 'linear-gradient(-90deg, rgba(30,64,175,0.25) 0%, rgba(30,64,175,0.02) 100%)',
                  stroke: '#1E40AF',
                  lineWidth: 2,
                }}
                axis={{
                  y: {
                    title: '规模',
                    labelFormatter: (v: number) =>
                      v >= 10000 ? `${(v / 10000).toFixed(1)}亿` : `${(v / 1000).toFixed(0)}k`,
                  },
                }}
                tooltip={{
                  items: [
                    {
                      field: 'aum',
                      name: '规模',
                      valueFormatter: (v: number) =>
                        v >= 10000 ? `${(v / 10000).toFixed(2)}亿` : `${v.toLocaleString()}万`,
                    },
                  ],
                }}
                height={340}
              />
            ) : (
              <div style={{ textAlign: 'center', padding: 60, color: '#94A3B8' }}>暂无AUM趋势数据</div>
            )}
          </Card>
        </Col>
      </Row>

      {/* AUM by Type + Product Status */}
      <Row gutter={[16, 16]} style={{ marginBottom: 16 }}>
        <Col xs={24} lg={12}>
          <Card
            title="AUM 按产品类型分布"
            styles={{ body: { padding: '12px 16px' } }}
            className="card-animated"
            style={{ animationDelay: '200ms' }}
          >
            <Pie
              data={stats.aum_by_type}
              angleField="value"
              colorField="type"
              radius={0.85}
              innerRadius={0.55}
              label={{
                text: 'type',
                position: 'outside',
                style: { fontSize: 12 },
              }}
              tooltip={{
                title: 'type',
                items: [
                  {
                    field: 'value',
                    name: '规模(万元)',
                    valueFormatter: (v: number) => `${v.toLocaleString()}`,
                  },
                ],
              }}
              scale={{ color: { range: chartColors } }}
              legend={{ position: 'bottom' }}
              height={320}
              animate={chartAnimation}
            />
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card
            title="产品状态分布"
            styles={{ body: { padding: '12px 16px' } }}
            className="card-animated"
            style={{ animationDelay: '250ms' }}
          >
            <Pie
              data={stats.products_by_status.map((d) => ({ type: d.status, value: d.count }))}
              angleField="value"
              colorField="type"
              radius={0.85}
              innerRadius={0.55}
              label={{
                text: (d: { type: string; value: number }) => `${d.type}: ${d.value}`,
                position: 'outside',
                style: { fontSize: 12 },
              }}
              tooltip={{
                title: 'type',
                items: [{ field: 'value', name: '数量' }],
              }}
              scale={{ color: { range: ['#059669', '#3B82F6', '#F59E0B', '#EF4444'] } }}
              legend={{ position: 'bottom' }}
              height={320}
              animate={chartAnimation}
            />
          </Card>
        </Col>
      </Row>

      {/* Top Customers + Channel Distribution */}
      <Row gutter={[16, 16]} style={{ marginBottom: 16 }}>
        <Col xs={24} lg={12}>
          <Card
            title="Top 5 客户持仓排行"
            styles={{ body: { padding: '12px 16px' } }}
            className="card-animated"
            style={{ animationDelay: '300ms' }}
          >
            <Bar
              data={stats.top_customers}
              xField="name"
              yField="total_amount"
              colorField="name"
              label={{
                text: (d: { total_amount: number }) => `${d.total_amount.toFixed(0)} 万`,
                position: 'right',
                style: { fontWeight: 600 },
              }}
              axis={{
                y: { title: '持仓金额(万元)' },
              }}
              scale={{ color: { range: chartColors } }}
              height={320}
              animate={chartAnimation}
            />
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card
            title="客户渠道分布"
            styles={{ body: { padding: '12px 16px' } }}
            className="card-animated"
            style={{ animationDelay: '350ms' }}
          >
            <Pie
              data={stats.channel_distribution.map((d) => ({ type: d.channel, value: d.count }))}
              angleField="value"
              colorField="type"
              radius={0.85}
              innerRadius={0.55}
              label={{
                text: (d: { type: string; value: number }) => `${d.type}: ${d.value}`,
                position: 'outside',
                style: { fontSize: 12 },
              }}
              scale={{ color: { range: chartColors } }}
              legend={{ position: 'bottom' }}
              height={320}
              animate={chartAnimation}
            />
          </Card>
        </Col>
      </Row>

      {/* Monthly Customers + Risk Distribution */}
      <Row gutter={[16, 16]}>
        <Col xs={24} lg={12}>
          <Card
            title="月度新增客户趋势"
            styles={{ body: { padding: '12px 16px' } }}
            className="card-animated"
            style={{ animationDelay: '400ms' }}
          >
            <Area
              data={stats.monthly_customers}
              xField="month"
              yField="count"
              style={{
                fill: 'linear-gradient(-90deg, rgba(124,58,237,0.25) 0%, rgba(124,58,237,0.02) 100%)',
                stroke: '#7C3AED',
                lineWidth: 2,
              }}
              point={{
                shapeField: 'circle',
                sizeField: 3,
                style: { fill: '#7C3AED', stroke: '#fff', lineWidth: 2 },
              }}
              axis={{
                y: {
                  title: '新增客户数',
                  tickCount: 5,
                  labelFormatter: (v: number) => `${Math.round(v)}`,
                },
              }}
              tooltip={{
                items: [{ field: 'count', name: '新增客户' }],
              }}
              height={320}
            />
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card
            title="客户风险偏好分布"
            styles={{ body: { padding: '12px 16px' } }}
            className="card-animated"
            style={{ animationDelay: '450ms' }}
          >
            <Pie
              data={stats.risk_distribution.map((d) => ({ type: d.type, value: d.count }))}
              angleField="value"
              colorField="type"
              radius={0.85}
              innerRadius={0.55}
              label={{
                text: (d: { type: string; value: number }) => `${d.type}: ${d.value}`,
                position: 'outside',
                style: { fontSize: 12 },
              }}
              scale={{ color: { range: ['#059669', '#3B82F6', '#EF4444'] } }}
              legend={{ position: 'bottom' }}
              height={320}
              animate={chartAnimation}
            />
          </Card>
        </Col>
      </Row>
    </div>
  );
}
