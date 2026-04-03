import { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Table, Input, Select, Space, Button, Card, Typography, Tag } from 'antd';
import { SearchOutlined, EyeOutlined, ReloadOutlined } from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';
import { useCustomerStore } from '../../stores/customerStore';
import { useDebouncedCallback } from '../../hooks/useDebounce';
import { ListPageSkeleton } from '../../components/Skeleton';
import type { Customer } from '../../types';
import { RISK_PREFERENCE_MAP } from '../../types';

const { Title } = Typography;

const riskColors: Record<string, string> = {
  conservative: 'green',
  moderate: 'blue',
  aggressive: 'red',
};

export default function CustomersPage() {
  const { customers, total, loading, filters, setFilters, fetchCustomers } = useCustomerStore();
  const navigate = useNavigate();

  useEffect(() => {
    fetchCustomers();
  }, []);

  const debouncedSearch = useDebouncedCallback(
    (value: string) => setFilters({ keyword: value, page: 1 })
  );

  const columns: ColumnsType<Customer> = [
    {
      title: '客户名称',
      dataIndex: 'name',
      width: 100,
      render: (name: string, record: Customer) => (
        <a onClick={() => navigate(`/customers/${record.id}`)} style={{ fontWeight: 600 }}>{name}</a>
      ),
    },
    {
      title: '所在公司',
      dataIndex: 'company',
      width: 150,
    },
    {
      title: '职位',
      dataIndex: 'title',
      width: 110,
    },
    {
      title: '联系电话',
      dataIndex: 'phone',
      width: 130,
      render: (v: string) => <span style={{ fontFamily: 'monospace' }}>{v}</span>,
    },
    {
      title: '风险偏好',
      dataIndex: 'risk_preference',
      width: 90,
      render: (pref: string) => (
        <Tag color={riskColors[pref]} style={{ borderRadius: 10 }}>
          {RISK_PREFERENCE_MAP[pref as keyof typeof RISK_PREFERENCE_MAP] || pref}
        </Tag>
      ),
    },
    {
      title: '总资产(万元)',
      dataIndex: 'total_assets',
      width: 120,
      align: 'right',
      render: (v: number) => <span style={{ fontFamily: 'monospace', fontWeight: 600 }}>{v?.toLocaleString() || '-'}</span>,
      sorter: (a, b) => a.total_assets - b.total_assets,
    },
    {
      title: '负责销售',
      dataIndex: 'sales_person',
      width: 90,
    },
    {
      title: '标签',
      dataIndex: 'tags',
      width: 160,
      render: (tags: string[]) =>
        tags?.map((tag) => <Tag key={tag} style={{ borderRadius: 10, fontSize: 11 }}>{tag}</Tag>) || '-',
    },
    {
      title: '操作',
      width: 80,
      render: (_: unknown, record: Customer) => (
        <Button type="link" icon={<EyeOutlined />} onClick={() => navigate(`/customers/${record.id}`)}>
          详情
        </Button>
      ),
    },
  ];

  if (loading && customers.length === 0) {
    return <ListPageSkeleton />;
  }

  return (
    <div className="page-transition">
      <Title level={4} style={{ marginTop: 0, marginBottom: 24, fontWeight: 700 }}>客户管理</Title>

      <Card
        style={{ marginBottom: 16, borderRadius: 12 }}
        className="filter-bar"
      >
        <Space wrap>
          <Input
            placeholder="搜索客户名称/公司/电话"
            prefix={<SearchOutlined />}
            allowClear
            style={{ width: 250, borderRadius: 8 }}
            onChange={(e) => debouncedSearch(e.target.value)}
          />
          <Select
            placeholder="风险偏好"
            allowClear
            style={{ width: 130 }}
            options={Object.entries(RISK_PREFERENCE_MAP).map(([k, v]) => ({ value: k, label: v }))}
            onChange={(value) => setFilters({ risk_preference: value, page: 1 })}
          />
          <Button icon={<ReloadOutlined />} onClick={fetchCustomers}>刷新</Button>
        </Space>
      </Card>

      <Card style={{ borderRadius: 12 }}>
        <Table
          rowKey="id"
          columns={columns}
          dataSource={customers}
          loading={loading}
          pagination={{
            current: filters.page,
            pageSize: filters.page_size,
            total,
            showSizeChanger: true,
            showTotal: (t) => `共 ${t} 条`,
            onChange: (page, pageSize) => setFilters({ page, page_size: pageSize }),
          }}
          scroll={{ x: 1100 }}
          size="middle"
          rowClassName={() => 'table-row-animated'}
          style={{ overflow: 'hidden' }}
        />
      </Card>
    </div>
  );
}
