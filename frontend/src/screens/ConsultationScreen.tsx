import React, { useState, useEffect, useRef } from 'react';
import {
  View,
  StyleSheet,
  ScrollView,
  KeyboardAvoidingView,
  Platform,
  Alert,
} from 'react-native';
import {
  Button,
  TextInput,
  Card,
  Paragraph,
  ActivityIndicator,
  Chip,
} from 'react-native-paper';
import { Camera, CameraType } from 'expo-camera';
import Voice from '@react-native-voice/voice';
import { WebSocketService, Message } from '../services/websocket';

export default function ConsultationScreen() {
  // 状态
  const [hasPermission, setHasPermission] = useState<boolean | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputText, setInputText] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);

  // 引用
  const cameraRef = useRef<Camera>(null);
  const wsRef = useRef<WebSocketService | null>(null);
  const scrollViewRef = useRef<ScrollView>(null);

  // 初始化
  useEffect(() => {
    initializeApp();
    return () => {
      cleanup();
    };
  }, []);

  const initializeApp = async () => {
    // 请求相机权限
    const { status } = await Camera.requestCameraPermissionsAsync();
    setHasPermission(status === 'granted');

    // 初始化语音识别
    Voice.onSpeechResults = onSpeechResults;
    Voice.onSpeechError = onSpeechError;

    // 连接WebSocket
    connectWebSocket();
  };

  const connectWebSocket = async () => {
    try {
      const userId = 'test_user_' + Date.now(); // 实际应用中应使用真实用户ID
      wsRef.current = new WebSocketService(userId);

      wsRef.current.onMessage((message: Message) => {
        setMessages((prev) => [...prev, message]);
        setIsProcessing(false);
        scrollToBottom();
      });

      await wsRef.current.connect();
      setIsConnected(true);
    } catch (error) {
      console.error('WebSocket连接失败:', error);
      Alert.alert('连接失败', '无法连接到服务器，请检查网络');
    }
  };

  const cleanup = () => {
    if (wsRef.current) {
      wsRef.current.disconnect();
    }
    Voice.destroy().then(Voice.removeAllListeners);
  };

  // 语音识别回调
  const onSpeechResults = (event: any) => {
    const text = event.value[0];
    setInputText(text);
    sendMessage(text);
  };

  const onSpeechError = (event: any) => {
    console.error('语音识别错误:', event.error);
    setIsListening(false);
  };

  // 开始/停止语音识别
  const toggleVoiceRecognition = async () => {
    if (isListening) {
      await Voice.stop();
      setIsListening(false);
    } else {
      try {
        await Voice.start('zh-CN');
        setIsListening(true);
      } catch (error) {
        console.error('启动语音识别失败:', error);
        Alert.alert('错误', '无法启动语音识别');
      }
    }
  };

  // 捕获视频帧
  const captureFrame = async (): Promise<string | undefined> => {
    if (!cameraRef.current) return undefined;

    try {
      const photo = await cameraRef.current.takePictureAsync({
        quality: 0.7,
        base64: true,
      });
      return photo.base64 ? `data:image/jpeg;base64,${photo.base64}` : undefined;
    } catch (error) {
      console.error('捕获视频帧失败:', error);
      return undefined;
    }
  };

  // 发送消息
  const sendMessage = async (text: string) => {
    if (!text.trim() || !wsRef.current || !isConnected) return;

    setIsProcessing(true);
    setInputText('');

    // 添加用户消息到界面
    const userMessage: Message = {
      type: 'user',
      text: text,
      timestamp: Date.now(),
    };
    setMessages((prev) => [...prev, userMessage]);

    // 捕获视频帧
    const videoFrame = await captureFrame();

    // 发送到后端
    wsRef.current.sendMessage(text, videoFrame);

    scrollToBottom();
  };

  const scrollToBottom = () => {
    setTimeout(() => {
      scrollViewRef.current?.scrollToEnd({ animated: true });
    }, 100);
  };

  // 渲染消息
  const renderMessage = (message: Message, index: number) => {
    const isUser = message.type === 'user';
    const isSystem = message.type === 'system';

    return (
      <Card
        key={index}
        style={[
          styles.messageCard,
          isUser ? styles.userMessage : styles.assistantMessage,
        ]}
      >
        <Card.Content>
          {!isUser && !isSystem && (
            <Chip icon="robot" style={styles.chip}>
              小搭
            </Chip>
          )}
          <Paragraph style={styles.messageText}>{message.text}</Paragraph>
          {message.metadata?.suggestions && (
            <View style={styles.suggestions}>
              {message.metadata.suggestions.map((suggestion: string, i: number) => (
                <Chip key={i} style={styles.suggestionChip}>
                  {suggestion}
                </Chip>
              ))}
            </View>
          )}
        </Card.Content>
      </Card>
    );
  };

  // 权限检查
  if (hasPermission === null) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" />
      </View>
    );
  }

  if (hasPermission === false) {
    return (
      <View style={styles.centerContainer}>
        <Paragraph>需要相机权限才能使用此功能</Paragraph>
      </View>
    );
  }

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      {/* 视频预览 */}
      <View style={styles.cameraContainer}>
        <Camera
          ref={cameraRef}
          style={styles.camera}
          type={CameraType.front}
        />
        {!isConnected && (
          <View style={styles.overlay}>
            <ActivityIndicator size="large" color="#fff" />
            <Paragraph style={styles.overlayText}>连接中...</Paragraph>
          </View>
        )}
      </View>

      {/* 消息列表 */}
      <ScrollView
        ref={scrollViewRef}
        style={styles.messagesContainer}
        contentContainerStyle={styles.messagesContent}
      >
        {messages.map((message, index) => renderMessage(message, index))}
        {isProcessing && (
          <View style={styles.processingContainer}>
            <ActivityIndicator size="small" />
            <Paragraph style={styles.processingText}>思考中...</Paragraph>
          </View>
        )}
      </ScrollView>

      {/* 输入区域 */}
      <View style={styles.inputContainer}>
        <TextInput
          style={styles.input}
          value={inputText}
          onChangeText={setInputText}
          placeholder="说点什么..."
          mode="outlined"
          disabled={isProcessing || !isConnected}
          onSubmitEditing={() => sendMessage(inputText)}
        />
        <Button
          mode="contained"
          onPress={toggleVoiceRecognition}
          style={[styles.voiceButton, isListening && styles.voiceButtonActive]}
          disabled={isProcessing || !isConnected}
          icon={isListening ? 'microphone' : 'microphone-outline'}
        >
          {isListening ? '停止' : '语音'}
        </Button>
        <Button
          mode="contained"
          onPress={() => sendMessage(inputText)}
          style={styles.sendButton}
          disabled={!inputText.trim() || isProcessing || !isConnected}
          icon="send"
        >
          发送
        </Button>
      </View>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  cameraContainer: {
    height: 200,
    position: 'relative',
  },
  camera: {
    flex: 1,
  },
  overlay: {
    ...StyleSheet.absoluteFillObject,
    backgroundColor: 'rgba(0,0,0,0.5)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  overlayText: {
    color: '#fff',
    marginTop: 8,
  },
  messagesContainer: {
    flex: 1,
  },
  messagesContent: {
    padding: 16,
  },
  messageCard: {
    marginBottom: 12,
    elevation: 2,
  },
  userMessage: {
    backgroundColor: '#e3f2fd',
    alignSelf: 'flex-end',
    maxWidth: '80%',
  },
  assistantMessage: {
    backgroundColor: '#fff',
    alignSelf: 'flex-start',
    maxWidth: '85%',
  },
  messageText: {
    fontSize: 16,
    lineHeight: 24,
  },
  chip: {
    marginBottom: 8,
    alignSelf: 'flex-start',
  },
  suggestions: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    marginTop: 8,
  },
  suggestionChip: {
    marginRight: 8,
    marginBottom: 4,
  },
  processingContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 16,
  },
  processingText: {
    marginLeft: 8,
    color: '#666',
  },
  inputContainer: {
    flexDirection: 'row',
    padding: 12,
    backgroundColor: '#fff',
    borderTopWidth: 1,
    borderTopColor: '#e0e0e0',
  },
  input: {
    flex: 1,
    marginRight: 8,
  },
  voiceButton: {
    marginRight: 8,
  },
  voiceButtonActive: {
    backgroundColor: '#f44336',
  },
  sendButton: {},
});
