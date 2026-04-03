import { useRef, useEffect, useState } from 'react';
import { Drawer, Input, Button, Typography, Space, Spin, Tag, Collapse } from 'antd';
import {
  SendOutlined, ClearOutlined, RobotOutlined, UserOutlined,
  ThunderboltOutlined, BulbOutlined,
} from '@ant-design/icons';
import ReactMarkdown from 'react-markdown';
import { useAgentStore } from '../../stores/agentStore';
import styles from './AgentChat.module.css';

const { Text } = Typography;

const suggestedPrompts = [
  { label: '分析张建国投资持续性', icon: <BulbOutlined /> },
  { label: '评估王志远的投资潜力', icon: <ThunderboltOutlined /> },
  { label: '给我赵敏的跟进建议', icon: <BulbOutlined /> },
  { label: '查看所有债券型产品', icon: <ThunderboltOutlined /> },
  { label: '黄磊持有哪些产品？', icon: <BulbOutlined /> },
  { label: '业务数据概览', icon: <ThunderboltOutlined /> },
];

export default function AgentChat() {
  const { messages, loading, panelOpen, sendMessage, setPanelOpen, clearMessages } = useAgentStore();
  const [input, setInput] = useState('');
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = (text?: string) => {
    const msg = text || input.trim();
    if (!msg || loading) return;
    setInput('');
    sendMessage(msg);
  };

  return (
    <Drawer
      title={
        <Space>
          <div style={{
            width: 28, height: 28, borderRadius: 6,
            background: '#1E40AF',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
          }}>
            <RobotOutlined style={{ color: '#fff', fontSize: 14 }} />
          </div>
          <span style={{ fontWeight: 600 }}>AI 智能助手</span>
        </Space>
      }
      placement="right"
      size="large"
      open={panelOpen}
      onClose={() => setPanelOpen(false)}
      extra={
        <Button size="small" icon={<ClearOutlined />} onClick={clearMessages}>清空</Button>
      }
      styles={{ body: { padding: 0, display: 'flex', flexDirection: 'column' } }}
    >
      <div className={styles.messageList}>
        {messages.length === 0 && (
          <div className={styles.welcome}>
            <div style={{ textAlign: 'center' }}>
              <div style={{
                width: 56, height: 56, borderRadius: 14, margin: '0 auto 16px',
                background: '#1E40AF',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
              }}>
                <RobotOutlined style={{ fontSize: 30, color: '#fff' }} />
              </div>
              <Text strong style={{ display: 'block', fontSize: 16, marginBottom: 4 }}>您好！我是资管智能助手</Text>
              <Text type="secondary" style={{ fontSize: 13 }}>
                我可以查询产品、分析客户投资行为、评估客户潜力
              </Text>
              <div style={{ marginTop: 20, display: 'flex', flexWrap: 'wrap', gap: 8, justifyContent: 'center' }}>
                {suggestedPrompts.map((p) => (
                  <Tag
                    key={p.label}
                    icon={p.icon}
                    className={styles.promptTag}
                    onClick={() => handleSend(p.label)}
                    style={{ cursor: 'pointer', borderRadius: 16, padding: '4px 12px', fontSize: 12 }}
                  >
                    {p.label}
                  </Tag>
                ))}
              </div>
            </div>
          </div>
        )}
        {messages.map((msg, idx) => (
          <div key={idx} className={`${styles.message} ${styles[msg.role]}`}>
            <div className={styles.avatar}>
              {msg.role === 'user' ? <UserOutlined /> : <RobotOutlined />}
            </div>
            <div className={styles.bubble}>
              {msg.thinking && msg.thinking.length > 0 && (
                <Collapse
                  size="small"
                  ghost
                  items={[{
                    key: '1',
                    label: <Text type="secondary" style={{ fontSize: 11 }}>思考过程 ({msg.thinking.length}步)</Text>,
                    children: (
                      <div style={{ fontSize: 11, color: '#888' }}>
                        {msg.thinking.map((t, i) => (
                          <div key={i} style={{ padding: '2px 0' }}>• {t}</div>
                        ))}
                      </div>
                    ),
                  }]}
                  style={{ marginBottom: 4 }}
                />
              )}
              {msg.content ? (
                <div className={styles.markdownContent}>
                  <ReactMarkdown>{msg.content}</ReactMarkdown>
                </div>
              ) : (
                loading && idx === messages.length - 1 ? <Spin size="small" /> : null
              )}
            </div>
          </div>
        ))}
        <div ref={bottomRef} />
      </div>
      <div className={styles.inputArea}>
        <Input.TextArea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onPressEnter={(e) => {
            if (!e.shiftKey) {
              e.preventDefault();
              handleSend();
            }
          }}
          placeholder="输入你的问题..."
          autoSize={{ minRows: 1, maxRows: 4 }}
          disabled={loading}
          style={{ flex: 1, borderRadius: 10 }}
        />
        <Button
          type="primary"
          icon={<SendOutlined />}
          onClick={() => handleSend()}
          loading={loading}
          style={{
            marginLeft: 8,
            borderRadius: 8,
          }}
        />
      </div>
    </Drawer>
  );
}
