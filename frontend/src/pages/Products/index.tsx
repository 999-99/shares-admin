import { useEffect } from 'react';
import {
  Table, Tag, Input, Select, Space, Button, Card, Typography, Badge,
} from 'antd';
import { SearchOutlined, EyeOutlined, ReloadOutlined } from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';
import { useProductStore } from '../../stores/productStore';
import { useDebouncedCallback } from '../../hooks/useDebounce';
import { ListPageSkeleton } from '../../components/Skeleton';
import type { Product } from '../../types';
import { PRODUCT_TYPE_MAP, PRODUCT_STATUS_MAP, RISK_LEVEL_MAP } from '../../types';
import ProductDetail from './ProductDetail';

const { Title } = Typography;

const typeColors: Record<string, string> = {
  stock: 'volcano',
  bond: 'cyan',
  hybrid: 'purple',
  money_market: 'lime',
  index: 'geekblue',
  qdii: 'gold',
};

const statusConfig: Record<string, { status: 'success' | 'processing' | 'warning' | 'error'; color: string }> = {
  open: { status: 'success', color: '#52c41a' },
  raising: { status: 'processing', color: '#1677ff' },
  closed: { status: 'warning', color: '#faad14' },
  liquidated: { status: 'error', color: '#ff4d4f' },
};

export default function ProductsPage() {
  const {
    products, total, loading, filters,
    setFilters, fetchProducts, selectProduct, drawerOpen, setDrawerOpen, selectedProduct,
  } = useProductStore();

  useEffect(() => {
    fetchProducts();
  }, []);

  const debouncedSearch = useDebouncedCallback(
    (value: string) => setFilters({ keyword: value, page: 1 })
  );

  const columns: ColumnsType<Product> = [
    {
      title: '产品代码',
      dataIndex: 'code',
      width: 100,
      render: (code: string) => (
        <span style={{ fontFamily: 'monospace', fontWeight: 600, color: '#1E40AF' }}>{code}</span>
      ),
    },
    {
      title: '产品名称',
      dataIndex: 'name',
      width: 180,
      render: (name: string, record: Product) => (
        <a onClick={() => selectProduct(record)} style={{ fontWeight: 500 }}>{name}</a>
      ),
    },
    {
      title: '类型',
      dataIndex: 'type',
      width: 90,
      render: (type: string) => (
        <Tag color={typeColors[type]} style={{ borderRadius: 10, fontWeight: 500 }}>
          {PRODUCT_TYPE_MAP[type as keyof typeof PRODUCT_TYPE_MAP] || type}
        </Tag>
      ),
    },
    {
      title: '最新净值',
      dataIndex: 'nav',
      width: 100,
      align: 'right',
      render: (nav: number) => (
        <span style={{ color: nav >= 1 ? '#16a34a' : '#dc2626', fontWeight: 700, fontFamily: 'monospace' }}>
          {nav.toFixed(4)}
        </span>
      ),
      sorter: (a, b) => a.nav - b.nav,
    },
    {
      title: '当前规模(万元)',
      dataIndex: 'current_size',
      width: 130,
      align: 'right',
      render: (size: number) => (
        <span style={{ fontFamily: 'monospace' }}>{size?.toLocaleString() || '-'}</span>
      ),
      sorter: (a, b) => (a.current_size || 0) - (b.current_size || 0),
    },
    {
      title: '风险等级',
      dataIndex: 'risk_level',
      width: 90,
      render: (level: string) => {
        const colors: Record<string, string> = { R1: '#52c41a', R2: '#1890ff', R3: '#faad14', R4: '#fa541c', R5: '#f5222d' };
        return (
          <Tag color={colors[level]} style={{ borderRadius: 10 }}>
            {RISK_LEVEL_MAP[level as keyof typeof RISK_LEVEL_MAP] || level}
          </Tag>
        );
      },
    },
    {
      title: '基金经理',
      dataIndex: 'fund_manager',
      width: 100,
    },
    {
      title: '状态',
      dataIndex: 'status',
      width: 90,
      render: (status: string) => {
        const cfg = statusConfig[status] || { status: 'default' as const, color: '#999' };
        return (
          <Badge
            status={cfg.status}
            text={<span style={{ fontSize: 13 }}>{PRODUCT_STATUS_MAP[status as keyof typeof PRODUCT_STATUS_MAP] || status}</span>}
          />
        );
      },
    },
    {
      title: '操作',
      width: 80,
      render: (_: unknown, record: Product) => (
        <Button type="link" icon={<EyeOutlined />} onClick={() => selectProduct(record)}>
          详情
        </Button>
      ),
    },
  ];

  if (loading && products.length === 0) {
    return <ListPageSkeleton />;
  }

  return (
    <div className="page-transition">
      <Title level={4} style={{ marginTop: 0, marginBottom: 24, fontWeight: 700 }}>产品货架</Title>

      <Card
        style={{ marginBottom: 16, borderRadius: 12 }}
        className="filter-bar"
      >
        <Space wrap>
          <Input
            placeholder="搜索产品名称/代码"
            prefix={<SearchOutlined />}
            allowClear
            style={{ width: 220, borderRadius: 8 }}
            onChange={(e) => debouncedSearch(e.target.value)}
          />
          <Select
            placeholder="产品类型"
            allowClear
            style={{ width: 130 }}
            options={Object.entries(PRODUCT_TYPE_MAP).map(([k, v]) => ({ value: k, label: v }))}
            onChange={(value) => setFilters({ type: value, page: 1 })}
          />
          <Select
            placeholder="产品状态"
            allowClear
            style={{ width: 130 }}
            options={Object.entries(PRODUCT_STATUS_MAP).map(([k, v]) => ({ value: k, label: v }))}
            onChange={(value) => setFilters({ status: value, page: 1 })}
          />
          <Button icon={<ReloadOutlined />} onClick={fetchProducts}>刷新</Button>
        </Space>
      </Card>

      <Card style={{ borderRadius: 12 }}>
        <Table
          rowKey="id"
          columns={columns}
          dataSource={products}
          loading={loading}
          pagination={{
            current: filters.page,
            pageSize: filters.page_size,
            total,
            showSizeChanger: true,
            showTotal: (t) => `共 ${t} 条`,
            onChange: (page, pageSize) => setFilters({ page, page_size: pageSize }),
          }}
          scroll={{ x: 1000 }}
          size="middle"
          rowClassName={() => 'table-row-animated'}
          style={{ overflow: 'hidden' }}
        />
      </Card>

      <ProductDetail
        product={selectedProduct}
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
      />
    </div>
  );
}
