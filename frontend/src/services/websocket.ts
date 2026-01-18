/**
 * WebSocket服务 - 与后端实时通信
 */
import { io, Socket } from 'socket.io-client';

// 后端API地址（开发环境）
const API_URL = 'http://localhost:8000';

export interface Message {
  type: 'user' | 'assistant' | 'system';
  text: string;
  timestamp: number;
  metadata?: any;
}

export class WebSocketService {
  private socket: Socket | null = null;
  private userId: string;
  private messageCallback: ((message: Message) => void) | null = null;

  constructor(userId: string) {
    this.userId = userId;
  }

  /**
   * 连接到WebSocket服务器
   */
  connect(): Promise<void> {
    return new Promise((resolve, reject) => {
      try {
        // 使用WebSocket连接
        const wsUrl = API_URL.replace('http', 'ws');
        this.socket = io(wsUrl, {
          transports: ['websocket'],
          path: `/ws/${this.userId}`,
        });

        this.socket.on('connect', () => {
          console.log('[WebSocket] 已连接');
          resolve();
        });

        this.socket.on('disconnect', () => {
          console.log('[WebSocket] 已断开');
        });

        this.socket.on('message', (data: any) => {
          if (this.messageCallback) {
            this.messageCallback(data);
          }
        });

        this.socket.on('error', (error: any) => {
          console.error('[WebSocket] 错误:', error);
          reject(error);
        });
      } catch (error) {
        reject(error);
      }
    });
  }

  /**
   * 发送消息
   */
  sendMessage(message: string, videoFrame?: string): void {
    if (!this.socket || !this.socket.connected) {
      console.error('[WebSocket] 未连接');
      return;
    }

    this.socket.emit('message', {
      type: 'voice',
      content: message,
      video_frame: videoFrame,
    });
  }

  /**
   * 设置消息回调
   */
  onMessage(callback: (message: Message) => void): void {
    this.messageCallback = callback;
  }

  /**
   * 断开连接
   */
  disconnect(): void {
    if (this.socket) {
      this.socket.disconnect();
      this.socket = null;
    }
  }
}
