export type ProductType = 'stock' | 'bond' | 'hybrid' | 'money_market' | 'index' | 'qdii';
export type ProductStatus = 'raising' | 'open' | 'closed' | 'liquidated';
export type RiskLevel = 'R1' | 'R2' | 'R3' | 'R4' | 'R5';
export type RiskPreference = 'conservative' | 'moderate' | 'aggressive';
export type ContactType = 'phone' | 'meeting' | 'wechat' | 'email' | 'visit';
export type HoldingStatus = 'holding' | 'redeemed' | 'partial_redeemed';

export interface Product {
  id: string;
  name: string;
  code: string;
  type: ProductType;
  status: ProductStatus;
  nav: number;
  nav_date: string;
  inception_date: string;
  inception_size: number;
  current_size: number;
  fund_manager: string;
  risk_level: RiskLevel;
  management_fee: number;
  description: string;
  created_at: string;
  updated_at: string;
}

export interface Customer {
  id: string;
  name: string;
  phone: string;
  email: string;
  company: string;
  title: string;
  risk_preference: RiskPreference;
  total_assets: number;
  channel: string;
  sales_person: string;
  tags: string[];
  created_at: string;
  updated_at: string;
}

export interface Holding {
  id: string;
  customer_id: string;
  product_id: string;
  shares: number;
  amount: number;
  purchase_date: string;
  status: HoldingStatus;
  created_at: string;
  updated_at: string;
  product?: Product;
  customer?: Customer;
}

export interface FollowUp {
  id: string;
  customer_id: string;
  product_id: string | null;
  contact_type: ContactType;
  content: string;
  follow_up_date: string;
  next_action: string | null;
  created_at: string;
  product?: Product;
}

export interface DashboardStats {
  total_products: number;
  total_customers: number;
  total_aum: number;
  active_products: number;
  total_holdings_amount: number;
  aum_by_type: { type: string; value: number }[];
  products_by_status: { status: string; count: number }[];
  top_customers: { name: string; total_amount: number }[];
  monthly_customers: { month: string; count: number }[];
  channel_distribution: { channel: string; count: number }[];
  risk_distribution: { type: string; count: number }[];
  nav_trends: { product: string; month: string; nav: number }[];
  aum_monthly: { month: string; aum: number }[];
}

export interface AgentMessage {
  role: 'user' | 'assistant';
  content: string;
  thinking?: string[];
  timestamp: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}

export interface Role {
  id: string;
  name: string;
  description: string | null;
  permissions: string[];
  menu_keys: string[];
  created_at: string;
}

export interface UserInfo {
  id: string;
  username: string;
  display_name: string;
  email: string | null;
  role_id: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  role: Role | null;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export const PRODUCT_TYPE_MAP: Record<ProductType, string> = {
  stock: '股票型',
  bond: '债券型',
  hybrid: '混合型',
  money_market: '货币型',
  index: '指数型',
  qdii: 'QDII',
};

export const PRODUCT_STATUS_MAP: Record<ProductStatus, string> = {
  raising: '募集中',
  open: '运作中',
  closed: '封闭中',
  liquidated: '已清盘',
};

export const RISK_LEVEL_MAP: Record<RiskLevel, string> = {
  R1: '低风险',
  R2: '中低风险',
  R3: '中风险',
  R4: '中高风险',
  R5: '高风险',
};

export const RISK_PREFERENCE_MAP: Record<RiskPreference, string> = {
  conservative: '保守型',
  moderate: '稳健型',
  aggressive: '进取型',
};

export const CONTACT_TYPE_MAP: Record<ContactType, string> = {
  phone: '电话',
  meeting: '会议',
  wechat: '微信',
  email: '邮件',
  visit: '拜访',
};

export const HOLDING_STATUS_MAP: Record<HoldingStatus, string> = {
  holding: '持有中',
  redeemed: '已赎回',
  partial_redeemed: '部分赎回',
};
