import React from 'react';
import { View, StyleSheet, ScrollView } from 'react-native';
import { Button, Card, Title, Paragraph } from 'react-native-paper';

export default function HomeScreen({ navigation }: any) {
  return (
    <ScrollView style={styles.container}>
      <View style={styles.content}>
        <Card style={styles.card}>
          <Card.Cover source={{ uri: 'https://picsum.photos/700/300' }} />
          <Card.Content>
            <Title style={styles.title}>欢迎使用AI穿搭助手</Title>
            <Paragraph style={styles.paragraph}>
              我是你的专属AI穿搭顾问"小搭"，通过实时视频交互，为你提供专业的穿搭建议。
            </Paragraph>
          </Card.Content>
        </Card>

        <Card style={styles.card}>
          <Card.Content>
            <Title>核心功能</Title>
            <Paragraph style={styles.feature}>
              ✨ 实时视频穿搭咨询{'\n'}
              👗 智能衣橱管理{'\n'}
              🎨 个性化风格推荐{'\n'}
              📊 身材分析与建议
            </Paragraph>
          </Card.Content>
        </Card>

        <Button
          mode="contained"
          style={styles.button}
          onPress={() => navigation.navigate('Consultation')}
          icon="video"
        >
          开始穿搭咨询
        </Button>

        <Button
          mode="outlined"
          style={styles.button}
          onPress={() => navigation.navigate('Wardrobe')}
          icon="hanger"
        >
          我的衣橱
        </Button>

        <Card style={styles.card}>
          <Card.Content>
            <Title>使用说明</Title>
            <Paragraph style={styles.instruction}>
              1. 点击"开始穿搭咨询"进入视频界面{'\n'}
              2. 告诉我你的穿搭需求（如"参加婚礼"）{'\n'}
              3. 根据我的引导展示你的身材或衣服{'\n'}
              4. 我会给出专业的穿搭建议
            </Paragraph>
          </Card.Content>
        </Card>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  content: {
    padding: 16,
  },
  card: {
    marginBottom: 16,
    elevation: 4,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    marginTop: 8,
  },
  paragraph: {
    fontSize: 16,
    marginTop: 8,
    lineHeight: 24,
  },
  feature: {
    fontSize: 16,
    marginTop: 8,
    lineHeight: 28,
  },
  instruction: {
    fontSize: 14,
    marginTop: 8,
    lineHeight: 22,
    color: '#666',
  },
  button: {
    marginBottom: 12,
    paddingVertical: 8,
  },
});
