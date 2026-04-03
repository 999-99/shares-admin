import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Card, Descriptions, Table, Tag, Timeline, Typography, Spin, Button,
  Space, Modal, Form, Input, Select, DatePicker, Empty, message, Badge, Row, Col,
} from 'antd';
import {
  ArrowLeftOutlined, PlusOutlined, PhoneOutlined, MailOutlined,
  MessageOutlined, TeamOutlined, EnvironmentOutlined,
  WalletOutlined, FundOutlined, UserOutlined,
} from '@ant-design/icons';
import dayjs from 'dayjs';
import { customerService } from '../../services/customerService';
import type { Customer, Holding, FollowUp } from '../../types';
import {
  RISK_PREFERENCE_MAP, PRODUCT_TYPE_MAP, CONTACT_TYPE_MAP, HOLDING_STATUS_MAP,
} from '../../types';

const { Title, Text } = Typography;

const contactIcons: Record<string, React.ReactNode> = {
  phone: <PhoneOutlined />,
  email: <MailOutlined />,
  wechat: <MessageOutlined />,
  meeting: <TeamOutlined />,
  visit: <EnvironmentOutlined />,
};

export default function CustomerDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [customer, setCustomer] = useState<Customer | null>(null);
  const [holdings, setHoldings] = useState<(Holding & { product_name?: string; product_code?: string; product_type?: string; product_nav?: number })[]>([]);
  const [followUps, setFollowUps] = useState<(FollowUp & { product_name?: string })[]>([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [form] = Form.useForm();

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    Promise.all([
      customerService.getById(id),
      customerService.getHoldings(id),
      customerService.getFollowUps(id),
    ])
      .then(([c, h, f]) => {
        setCustomer(c);
        setHoldings(h);
        setFollowUps(f);
      })
      .finally(() => setLoading(false));
  }, [id]);

  const handleAddFollowUp = async (values: Record<string, unknown>) => {
    if (!id) return;
    setSubmitting(true);
    try {
      await customerService.addFollowUp(id, {
        ...values,
        follow_up_date: (values.follow_up_date as dayjs.Dayjs).format('YYYY-MM-DD'),
      } as Partial<FollowUp>);
      message.success('跟进记录已添加');
      setModalOpen(false);
      form.resetFields();
      const updated = await customerService.getFollowUps(id);
      setFollowUps(updated);
    } catch {
      message.error('添加失败，请重试');
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: 120 }}>
        <Spin size="large" />
      </div>
    );
  }

  if (!customer) {
    return <Empty description="客户不存在" />;
  }

  const totalHoldingAmount = holdings.reduce((sum, h) => sum + (h.amount || 0), 0);
  const holdingCount = holdings.filter((h) => h.status === 'holding').length;

  return (
    <div>
      <Space style={{ marginBottom: 24 }}>
        <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/customers')}>返回列表</Button>
        <Title level={4} style={{ margin: 0, fontWeight: 700 }}>{customer.name}</Title>
      </Space>

      {/* Summary Stats */}
      <Row gutter={16} style={{ marginBottom: 16 }}>
        <Col xs={8}>
          <div style={{
            padding: '16px 20px', borderRadius: 8,
            background: '#fff',
            border: '1px solid #E2E8F0',
            borderLeft: '3px solid #1E40AF',
          }}>
            <div style={{ fontSize: 12, color: '#64748B', marginBottom: 6, display: 'flex', alignItems: 'center', gap: 4 }}>
              <WalletOutlined style={{ color: '#1E40AF' }} /> 总资产
            </div>
            <div style={{ fontSize: 22, fontWeight: 700, color: '#0F172A' }}>
              {customer.total_assets?.toLocaleString()} <span style={{ fontSize: 13, fontWeight: 400, color: '#64748B' }}>万元</span>
            </div>
          </div>
        </Col>
        <Col xs={8}>
          <div style={{
            padding: '16px 20px', borderRadius: 8,
            background: '#fff',
            border: '1px solid #E2E8F0',
            borderLeft: '3px solid #059669',
          }}>
            <div style={{ fontSize: 12, color: '#64748B', marginBottom: 6, display: 'flex', alignItems: 'center', gap: 4 }}>
              <FundOutlined style={{ color: '#059669' }} /> 持仓总额
            </div>
            <div style={{ fontSize: 22, fontWeight: 700, color: '#0F172A' }}>
              {totalHoldingAmount.toFixed(0)} <span style={{ fontSize: 13, fontWeight: 400, color: '#64748B' }}>万元</span>
            </div>
          </div>
        </Col>
        <Col xs={8}>
          <div style={{
            padding: '16px 20px', borderRadius: 8,
            background: '#fff',
            border: '1px solid #E2E8F0',
            borderLeft: '3px solid #7C3AED',
          }}>
            <div style={{ fontSize: 12, color: '#64748B', marginBottom: 6, display: 'flex', alignItems: 'center', gap: 4 }}>
              <UserOutlined style={{ color: '#7C3AED' }} /> 持有产品
            </div>
            <div style={{ fontSize: 22, fontWeight: 700, color: '#0F172A' }}>
              {holdingCount} <span style={{ fontSize: 13, fontWeight: 400, color: '#64748B' }}>个</span>
            </div>
          </div>
        </Col>
      </Row>

      <Card title="基本信息" style={{ marginBottom: 16, borderRadius: 12 }}>
        <Descriptions bordered column={{ xs: 1, sm: 2 }} size="small">
          <Descriptions.Item label="客户名称">{customer.name}</Descriptions.Item>
          <Descriptions.Item label="联系电话">{customer.phone || '-'}</Descriptions.Item>
          <Descriptions.Item label="邮箱">{customer.email || '-'}</Descriptions.Item>
          <Descriptions.Item label="所在公司">{customer.company || '-'}</Descriptions.Item>
          <Descriptions.Item label="职位">{customer.title || '-'}</Descriptions.Item>
          <Descriptions.Item label="风险偏好">
            {customer.risk_preference
              ? <Tag color={customer.risk_preference === 'aggressive' ? 'red' : customer.risk_preference === 'moderate' ? 'blue' : 'green'} style={{ borderRadius: 10 }}>
                  {RISK_PREFERENCE_MAP[customer.risk_preference] || customer.risk_preference}
                </Tag>
              : '-'}
          </Descriptions.Item>
          <Descriptions.Item label="渠道来源">{customer.channel || '-'}</Descriptions.Item>
          <Descriptions.Item label="负责销售">{customer.sales_person || '-'}</Descriptions.Item>
          <Descriptions.Item label="客户标签" span={2}>
            {customer.tags?.map((tag) => <Tag key={tag} style={{ borderRadius: 10 }}>{tag}</Tag>) || '-'}
          </Descriptions.Item>
        </Descriptions>
      </Card>

      <Card title="持有产品" style={{ marginBottom: 16, borderRadius: 12 }}>
        {holdings.length === 0 ? (
          <Empty description="暂无持仓记录" />
        ) : (
          <Table
            rowKey="id"
            dataSource={holdings}
            size="small"
            pagination={false}
            columns={[
              {
                title: '产品名称',
                dataIndex: 'product_name',
                width: 160,
                render: (v: string) => <span style={{ fontWeight: 500 }}>{v}</span>,
              },
              {
                title: '产品代码',
                dataIndex: 'product_code',
                width: 90,
                render: (v: string) => <span style={{ fontFamily: 'monospace', color: '#1E40AF' }}>{v}</span>,
              },
              {
                title: '类型',
                dataIndex: 'product_type',
                width: 90,
                render: (type: string) => (
                  <Tag style={{ borderRadius: 10 }}>{PRODUCT_TYPE_MAP[type as keyof typeof PRODUCT_TYPE_MAP] || type}</Tag>
                ),
              },
              {
                title: '持有金额(万元)',
                dataIndex: 'amount',
                width: 130,
                align: 'right',
                render: (v: number) => <span style={{ fontFamily: 'monospace', fontWeight: 600 }}>{v?.toFixed(2)}</span>,
              },
              {
                title: '持有份额',
                dataIndex: 'shares',
                width: 120,
                align: 'right',
                render: (v: number) => <span style={{ fontFamily: 'monospace' }}>{v?.toFixed(2)}</span>,
              },
              {
                title: '最新净值',
                dataIndex: 'product_nav',
                width: 100,
                align: 'right',
                render: (v: number) => (
                  <span style={{ color: v >= 1 ? '#16a34a' : '#dc2626', fontWeight: 600, fontFamily: 'monospace' }}>
                    {v?.toFixed(4)}
                  </span>
                ),
              },
              {
                title: '状态',
                dataIndex: 'status',
                width: 90,
                render: (s: string) => (
                  <Badge
                    status={s === 'holding' ? 'success' : 'default'}
                    text={HOLDING_STATUS_MAP[s as keyof typeof HOLDING_STATUS_MAP] || s}
                  />
                ),
              },
              {
                title: '购买日期',
                dataIndex: 'purchase_date',
                width: 110,
                render: (d: string) => d ? dayjs(d).format('YYYY-MM-DD') : '-',
              },
            ]}
            scroll={{ x: 900 }}
          />
        )}
      </Card>

      <Card
        title="跟进记录"
        style={{ borderRadius: 12 }}
        extra={
          <Button type="primary" icon={<PlusOutlined />} onClick={() => setModalOpen(true)}>
            新增跟进
          </Button>
        }
      >
        {followUps.length === 0 ? (
          <Empty description="暂无跟进记录" />
        ) : (
          <Timeline
            items={followUps.map((f) => ({
              dot: contactIcons[f.contact_type],
              children: (
                <div>
                  <Space>
                    <Text strong>{dayjs(f.follow_up_date).format('YYYY-MM-DD')}</Text>
                    <Tag style={{ borderRadius: 10 }}>{CONTACT_TYPE_MAP[f.contact_type] || f.contact_type}</Tag>
                    {f.product_name && <Tag color="blue" style={{ borderRadius: 10 }}>{f.product_name}</Tag>}
                  </Space>
                  <div style={{ margin: '8px 0', lineHeight: 1.6 }}>{f.content}</div>
                  {f.next_action && (
                    <Text type="secondary" style={{ fontSize: 12 }}>
                      下一步：{f.next_action}
                    </Text>
                  )}
                </div>
              ),
            }))}
          />
        )}
      </Card>

      <Modal
        title="新增跟进记录"
        open={modalOpen}
        onCancel={() => setModalOpen(false)}
        onOk={() => form.submit()}
        confirmLoading={submitting}
        destroyOnClose
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleAddFollowUp}
          initialValues={{ follow_up_date: dayjs(), contact_type: 'phone' }}
        >
          <Form.Item name="contact_type" label="联系方式" rules={[{ required: true }]}>
            <Select
              options={Object.entries(CONTACT_TYPE_MAP).map(([k, v]) => ({ value: k, label: v }))}
            />
          </Form.Item>
          <Form.Item name="follow_up_date" label="跟进日期" rules={[{ required: true }]}>
            <DatePicker style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="content" label="跟进内容" rules={[{ required: true, message: '请输入跟进内容' }]}>
            <Input.TextArea rows={4} placeholder="记录本次跟进的详细内容..." />
          </Form.Item>
          <Form.Item name="next_action" label="下一步计划">
            <Input placeholder="下一步要做什么？" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
