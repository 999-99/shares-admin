import { useEffect, useState } from 'react';
import {
  Table, Button, Card, Typography, Tag, Space, Modal, Form, Input, Select, Switch, message, Popconfirm, Badge,
} from 'antd';
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons';
import type { ColumnsType } from 'antd/es/table';
import api from '../../services/api';
import { ListPageSkeleton } from '../../components/Skeleton';
import type { UserInfo, Role, PaginatedResponse } from '../../types';

const { Title } = Typography;

export default function UserManagementPage() {
  const [users, setUsers] = useState<UserInfo[]>([]);
  const [roles, setRoles] = useState<Role[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingUser, setEditingUser] = useState<UserInfo | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [page, setPage] = useState(1);
  const [form] = Form.useForm();

  const fetchUsers = async () => {
    setLoading(true);
    try {
      const { data } = await api.get<PaginatedResponse<UserInfo>>('/users', { params: { page, page_size: 20 } });
      setUsers(data.items);
      setTotal(data.total);
    } finally {
      setLoading(false);
    }
  };

  const fetchRoles = async () => {
    try {
      const { data } = await api.get<Role[]>('/users/roles');
      setRoles(data);
    } catch { /* ignore */ }
  };

  useEffect(() => { fetchRoles(); }, []);
  useEffect(() => { fetchUsers(); }, [page]);

  const handleSubmit = async (values: Record<string, unknown>) => {
    setSubmitting(true);
    try {
      if (editingUser) {
        const payload: Record<string, unknown> = { ...values };
        if (!payload.password) delete payload.password;
        await api.put(`/users/${editingUser.id}`, payload);
        message.success('用户已更新');
      } else {
        await api.post('/users', values);
        message.success('用户已创建');
      }
      setModalOpen(false);
      form.resetFields();
      setEditingUser(null);
      fetchUsers();
    } catch {
      message.error('操作失败');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await api.delete(`/users/${id}`);
      message.success('用户已删除');
      fetchUsers();
    } catch {
      message.error('删除失败');
    }
  };

  const openEdit = (user: UserInfo) => {
    setEditingUser(user);
    form.setFieldsValue({
      display_name: user.display_name,
      email: user.email,
      role_id: user.role_id,
      is_active: user.is_active,
      password: '',
    });
    setModalOpen(true);
  };

  const openCreate = () => {
    setEditingUser(null);
    form.resetFields();
    setModalOpen(true);
  };

  const columns: ColumnsType<UserInfo> = [
    {
      title: '用户名',
      dataIndex: 'username',
      width: 130,
      render: (v: string) => <span style={{ fontWeight: 600 }}>{v}</span>,
    },
    {
      title: '显示名称',
      dataIndex: 'display_name',
      width: 120,
    },
    {
      title: '邮箱',
      dataIndex: 'email',
      width: 200,
      render: (v: string) => v || '-',
    },
    {
      title: '角色',
      dataIndex: 'role',
      width: 130,
      render: (role: Role | null) => {
        if (!role) return '-';
        return <Tag color={role.name === 'admin' ? 'red' : 'blue'} style={{ borderRadius: 10 }}>{role.description || role.name}</Tag>;
      },
    },
    {
      title: '状态',
      dataIndex: 'is_active',
      width: 80,
      render: (v: boolean) => <Badge status={v ? 'success' : 'error'} text={v ? '启用' : '禁用'} />,
    },
    {
      title: '操作',
      width: 140,
      render: (_: unknown, record: UserInfo) => (
        <Space>
          <Button type="link" size="small" icon={<EditOutlined />} onClick={() => openEdit(record)}>编辑</Button>
          <Popconfirm title="确定删除此用户?" onConfirm={() => handleDelete(record.id)}>
            <Button type="link" size="small" danger icon={<DeleteOutlined />}>删除</Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  if (loading && users.length === 0) {
    return <ListPageSkeleton />;
  }

  return (
    <div className="page-transition">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <Title level={4} style={{ margin: 0, fontWeight: 700 }}>用户管理</Title>
        <Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>新建用户</Button>
      </div>

      <Card style={{ borderRadius: 12 }}>
        <Table
          rowKey="id"
          columns={columns}
          dataSource={users}
          loading={loading}
          pagination={{
            current: page,
            pageSize: 20,
            total,
            showTotal: (t) => `共 ${t} 条`,
            onChange: setPage,
          }}
          size="middle"
          rowClassName={() => 'table-row-animated'}
        />
      </Card>

      <Modal
        title={editingUser ? '编辑用户' : '新建用户'}
        open={modalOpen}
        onCancel={() => { setModalOpen(false); setEditingUser(null); form.resetFields(); }}
        onOk={() => form.submit()}
        confirmLoading={submitting}
        destroyOnClose
      >
        <Form form={form} layout="vertical" onFinish={handleSubmit}>
          {!editingUser && (
            <Form.Item name="username" label="用户名" rules={[{ required: true, message: '请输入用户名' }]}>
              <Input placeholder="登录用户名" />
            </Form.Item>
          )}
          <Form.Item
            name="password"
            label={editingUser ? '新密码（留空不修改）' : '密码'}
            rules={editingUser ? [] : [{ required: true, message: '请输入密码' }]}
          >
            <Input.Password placeholder={editingUser ? '留空保持不变' : '登录密码'} />
          </Form.Item>
          <Form.Item name="display_name" label="显示名称" rules={[{ required: true, message: '请输入名称' }]}>
            <Input placeholder="用户显示名称" />
          </Form.Item>
          <Form.Item name="email" label="邮箱">
            <Input placeholder="邮箱地址" />
          </Form.Item>
          <Form.Item name="role_id" label="角色" rules={[{ required: true, message: '请选择角色' }]}>
            <Select
              placeholder="选择角色"
              options={roles.map((r) => ({ value: r.id, label: r.description || r.name }))}
            />
          </Form.Item>
          {editingUser && (
            <Form.Item name="is_active" label="启用状态" valuePropName="checked">
              <Switch checkedChildren="启用" unCheckedChildren="禁用" />
            </Form.Item>
          )}
        </Form>
      </Modal>
    </div>
  );
}
