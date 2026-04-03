import { useEffect, useState } from 'react';
import {
  Drawer, Descriptions, Tag, Table, Typography, Spin, Badge, Empty, Tabs,
} from 'antd';
import type { Product } from '../../types';
import {
  PRODUCT_TYPE_MAP, PRODUCT_STATUS_MAP, RISK_LEVEL_MAP,
} from '../../types';
import { productService } from '../../services/productService';
import dayjs from 'dayjs';

const { Paragraph } = Typography;

interface HolderRow {
  id: string;
  customer_name: string;
  customer_company: string;
  amount: number;
  shares: number;
  purchase_date: string;
}

interface Props {
  product: Product | null;
  open: boolean;
  onClose: () => void;
}

export default function ProductDetail({ product, open, onClose }: Props) {
  const [holders, setHolders] = useState<HolderRow[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (product?.id) {
      setLoading(true);
      productService
        .getHolders(product.id)
        .then(setHolders)
        .finally(() => setLoading(false));
    } else {
      setHolders([]);
    }
  }, [product?.id]);

  if (!product) return null;

  const navColor = product.nav >= 1 ? '#16a34a' : '#dc2626';
  const returnRate = ((product.nav - 1) * 100).toFixed(2);

  return (
    <Drawer
      title={
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <div style={{
            width: 40, height: 40, borderRadius: 8,
            background: '#1E40AF',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            color: '#fff', fontWeight: 700, fontSize: 14,
          }}>
            {product.code.slice(-2)}
          </div>
          <div>
            <div style={{ fontWeight: 600, fontSize: 16 }}>{product.name}</div>
            <span style={{ color: '#888', fontSize: 12 }}>{product.code}</span>
          </div>
        </div>
      }
      size="large"
      open={open}
      onClose={onClose}
    >
      {/* Quick Stats */}
      <div style={{ display: 'flex', gap: 12, marginBottom: 20, flexWrap: 'wrap' }}>
        <div style={{ flex: 1, minWidth: 120, padding: '14px 18px', background: '#F8FAFC', borderRadius: 8, textAlign: 'center', border: '1px solid #E2E8F0' }}>
          <div style={{ color: '#64748B', fontSize: 12, marginBottom: 4 }}>最新净值</div>
          <div style={{ color: navColor, fontWeight: 700, fontSize: 22, fontFamily: 'monospace' }}>{product.nav.toFixed(4)}</div>
          <div style={{ color: navColor, fontSize: 12 }}>{Number(returnRate) >= 0 ? '+' : ''}{returnRate}%</div>
        </div>
        <div style={{ flex: 1, minWidth: 120, padding: '14px 18px', background: '#F8FAFC', borderRadius: 8, textAlign: 'center', border: '1px solid #E2E8F0' }}>
          <div style={{ color: '#64748B', fontSize: 12, marginBottom: 4 }}>当前规模</div>
          <div style={{ fontWeight: 700, fontSize: 20, color: '#0F172A' }}>{product.current_size ? `${product.current_size.toLocaleString()}` : '-'}</div>
          <div style={{ color: '#64748B', fontSize: 12 }}>万元</div>
        </div>
        <div style={{ flex: 1, minWidth: 120, padding: '14px 18px', background: '#F8FAFC', borderRadius: 8, textAlign: 'center', border: '1px solid #E2E8F0' }}>
          <div style={{ color: '#64748B', fontSize: 12, marginBottom: 4 }}>管理费率</div>
          <div style={{ fontWeight: 700, fontSize: 20, color: '#0F172A' }}>{product.management_fee ? `${(product.management_fee * 100).toFixed(2)}%` : '-'}</div>
          <div style={{ color: '#64748B', fontSize: 12 }}>年化</div>
        </div>
      </div>

      <Tabs defaultActiveKey="info" items={[
        {
          key: 'info',
          label: '产品信息',
          children: (
            <>
              <Descriptions bordered column={2} size="small">
                <Descriptions.Item label="产品类型">
                  <Tag color="purple" style={{ borderRadius: 10 }}>{PRODUCT_TYPE_MAP[product.type] || product.type}</Tag>
                </Descriptions.Item>
                <Descriptions.Item label="产品状态">
                  <Badge
                    status={product.status === 'open' ? 'success' : product.status === 'raising' ? 'processing' : 'default'}
                    text={PRODUCT_STATUS_MAP[product.status] || product.status}
                  />
                </Descriptions.Item>
                <Descriptions.Item label="风险等级">
                  {RISK_LEVEL_MAP[product.risk_level] || product.risk_level}
                </Descriptions.Item>
                <Descriptions.Item label="净值日期">
                  {product.nav_date ? dayjs(product.nav_date).format('YYYY-MM-DD') : '-'}
                </Descriptions.Item>
                <Descriptions.Item label="成立日期">
                  {product.inception_date ? dayjs(product.inception_date).format('YYYY-MM-DD') : '-'}
                </Descriptions.Item>
                <Descriptions.Item label="成立规模">
                  {product.inception_size ? `${product.inception_size.toLocaleString()} 万元` : '-'}
                </Descriptions.Item>
                <Descriptions.Item label="基金经理" span={2}>
                  {product.fund_manager || '-'}
                </Descriptions.Item>
                <Descriptions.Item label="产品简介" span={2}>
                  <Paragraph style={{ margin: 0, fontSize: 13 }}>
                    {product.description || '-'}
                  </Paragraph>
                </Descriptions.Item>
              </Descriptions>
            </>
          ),
        },
        {
          key: 'holders',
          label: `持有客户 (${holders.length})`,
          children: loading ? (
            <div style={{ textAlign: 'center', padding: 40 }}><Spin /></div>
          ) : holders.length === 0 ? (
            <Empty description="暂无客户持有该产品" />
          ) : (
            <Table
              rowKey="id"
              dataSource={holders}
              size="small"
              pagination={false}
              columns={[
                { title: '客户名称', dataIndex: 'customer_name', width: 100 },
                { title: '所在公司', dataIndex: 'customer_company', width: 120 },
                {
                  title: '持有金额(万元)',
                  dataIndex: 'amount',
                  width: 120,
                  align: 'right',
                  render: (v: number) => <span style={{ fontFamily: 'monospace', fontWeight: 600 }}>{v?.toFixed(2)}</span>,
                },
                {
                  title: '购买日期',
                  dataIndex: 'purchase_date',
                  width: 110,
                  render: (d: string) => d ? dayjs(d).format('YYYY-MM-DD') : '-',
                },
              ]}
            />
          ),
        },
      ]} />
    </Drawer>
  );
}
