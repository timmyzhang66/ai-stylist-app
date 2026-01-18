import React, { useState } from 'react';
import { View, StyleSheet, FlatList, Image } from 'react-native';
import {
  Card,
  Title,
  Paragraph,
  Button,
  FAB,
  Chip,
  Searchbar,
} from 'react-native-paper';

// 示例数据
const SAMPLE_WARDROBE = [
  {
    id: '1',
    type: '上衣',
    subType: 'T恤',
    color: '白色',
    style: '休闲',
    brand: 'Uniqlo',
    imageUrl: 'https://picsum.photos/200/300?random=1',
    tags: ['基础款', '百搭'],
    wearCount: 15,
  },
  {
    id: '2',
    type: '裤子',
    subType: '牛仔裤',
    color: '蓝色',
    style: '休闲',
    brand: 'Levi\'s',
    imageUrl: 'https://picsum.photos/200/300?random=2',
    tags: ['经典', '显瘦'],
    wearCount: 20,
  },
  {
    id: '3',
    type: '连衣裙',
    subType: '连衣裙',
    color: '黑色',
    style: '优雅',
    brand: 'Zara',
    imageUrl: 'https://picsum.photos/200/300?random=3',
    tags: ['正式', '修身'],
    wearCount: 5,
  },
];

export default function WardrobeScreen() {
  const [searchQuery, setSearchQuery] = useState('');
  const [wardrobe, setWardrobe] = useState(SAMPLE_WARDROBE);

  const renderItem = ({ item }: any) => (
    <Card style={styles.card}>
      <Card.Cover source={{ uri: item.imageUrl }} />
      <Card.Content>
        <Title>{item.subType}</Title>
        <Paragraph>
          颜色: {item.color} | 风格: {item.style}
        </Paragraph>
        <Paragraph>品牌: {item.brand}</Paragraph>
        <View style={styles.tagsContainer}>
          {item.tags.map((tag: string, index: number) => (
            <Chip key={index} style={styles.tag}>
              {tag}
            </Chip>
          ))}
        </View>
        <Paragraph style={styles.wearCount}>
          穿着次数: {item.wearCount}
        </Paragraph>
      </Card.Content>
      <Card.Actions>
        <Button>编辑</Button>
        <Button>删除</Button>
      </Card.Actions>
    </Card>
  );

  return (
    <View style={styles.container}>
      <Searchbar
        placeholder="搜索衣物..."
        onChangeText={setSearchQuery}
        value={searchQuery}
        style={styles.searchbar}
      />

      {wardrobe.length === 0 ? (
        <View style={styles.emptyContainer}>
          <Paragraph>你的衣橱还是空的</Paragraph>
          <Paragraph>开始添加你的第一件衣物吧！</Paragraph>
        </View>
      ) : (
        <FlatList
          data={wardrobe}
          renderItem={renderItem}
          keyExtractor={(item) => item.id}
          contentContainerStyle={styles.list}
          numColumns={2}
        />
      )}

      <FAB
        style={styles.fab}
        icon="plus"
        label="添加衣物"
        onPress={() => {
          // TODO: 打开添加衣物界面
          console.log('添加衣物');
        }}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  searchbar: {
    margin: 16,
    elevation: 4,
  },
  list: {
    padding: 8,
  },
  card: {
    flex: 1,
    margin: 8,
    maxWidth: '46%',
  },
  tagsContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    marginTop: 8,
  },
  tag: {
    marginRight: 4,
    marginBottom: 4,
  },
  wearCount: {
    marginTop: 8,
    fontSize: 12,
    color: '#666',
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 32,
  },
  fab: {
    position: 'absolute',
    right: 16,
    bottom: 16,
  },
});
