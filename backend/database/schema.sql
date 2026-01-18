-- AI穿搭助手数据库表结构 (MySQL版本)
-- 在MySQL中执行此脚本

-- 设置字符集
SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- ==================== 用户表 ====================

-- 用户基本信息表
CREATE TABLE IF NOT EXISTS users (
  id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
  email VARCHAR(255) UNIQUE NOT NULL,
  name VARCHAR(100),
  avatar_url TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='用户基本信息表';

-- 用户资料表
CREATE TABLE IF NOT EXISTS user_profiles (
  id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
  user_id CHAR(36) NOT NULL,
  body_type VARCHAR(50) COMMENT '梨形、沙漏型、苹果型、矩形、倒三角',
  skin_tone VARCHAR(50) COMMENT '冷色调、暖色调、中性色调',
  height DECIMAL(5,2) COMMENT '身高（cm）',
  weight DECIMAL(5,2) COMMENT '体重（kg）',
  measurements JSON COMMENT '三围等详细数据 {"bust": 90, "waist": 70, "hip": 95}',
  preferences JSON COMMENT '风格偏好 {"styles": ["优雅", "休闲"], "colors": ["黑色", "白色"]}',
  budget_range VARCHAR(50) COMMENT '预算范围',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY unique_user (user_id),
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  INDEX idx_user_id (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='用户详细资料表';

-- ==================== 衣橱表 ====================

-- 数字衣橱表
CREATE TABLE IF NOT EXISTS wardrobe_items (
  id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
  user_id CHAR(36) NOT NULL,
  type VARCHAR(50) NOT NULL COMMENT '上衣、裤子、裙子、连衣裙、外套等',
  sub_type VARCHAR(50) COMMENT '具体类型：T恤、衬衫、牛仔裤等',
  style VARCHAR(50) COMMENT '休闲、正式、运动、优雅等',
  color VARCHAR(50),
  material VARCHAR(50),
  brand VARCHAR(100),
  purchase_date DATE,
  price DECIMAL(10,2),
  image_url TEXT,
  tags JSON COMMENT '标签数组',
  wear_count INT DEFAULT 0,
  last_worn_at TIMESTAMP NULL,
  notes TEXT COMMENT '用户备注',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  INDEX idx_user_id (user_id),
  INDEX idx_type (type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='用户数字衣橱表';

-- ==================== 咨询会话表 ====================

-- 咨询会话表
CREATE TABLE IF NOT EXISTS consultation_sessions (
  id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
  user_id CHAR(36) NOT NULL,
  occasion VARCHAR(100) COMMENT '场合：婚礼、面试、约会等',
  requirements TEXT COMMENT '用户需求描述',
  weather_data JSON COMMENT '天气信息',
  conversation_history JSON COMMENT '对话记录',
  visual_analyses JSON COMMENT '视觉分析结果数组',
  recommendations JSON COMMENT '推荐方案',
  satisfaction_score TINYINT CHECK (satisfaction_score >= 1 AND satisfaction_score <= 5) COMMENT '满意度评分（1-5）',
  feedback TEXT COMMENT '用户反馈',
  duration_seconds INT COMMENT '咨询时长',
  api_cost DECIMAL(10,4) COMMENT '本次咨询的API成本',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  completed_at TIMESTAMP NULL,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  INDEX idx_user_id (user_id),
  INDEX idx_created_at (created_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='咨询会话记录表';

-- ==================== 穿搭方案表 ====================

-- 穿搭方案表
CREATE TABLE IF NOT EXISTS outfit_plans (
  id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
  user_id CHAR(36) NOT NULL,
  session_id CHAR(36),
  name VARCHAR(100) COMMENT '方案名称',
  occasion VARCHAR(100) COMMENT '场合',
  items JSON COMMENT '包含的单品ID数组 [{"wardrobe_id": "xxx", "type": "上衣"}]',
  accessories JSON COMMENT '配饰建议 [{"type": "项链", "suggestion": "金色细链"}]',
  styling_tips TEXT COMMENT '穿搭技巧',
  image_url TEXT COMMENT '方案效果图',
  is_favorite BOOLEAN DEFAULT FALSE,
  wear_count INT DEFAULT 0,
  last_worn_at TIMESTAMP NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (session_id) REFERENCES consultation_sessions(id) ON DELETE SET NULL,
  INDEX idx_user_id (user_id),
  INDEX idx_favorite (is_favorite)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='穿搭方案表';

-- ==================== 知识库表 ====================

-- 时尚知识库表（用于RAG）
CREATE TABLE IF NOT EXISTS fashion_knowledge (
  id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
  category VARCHAR(50) COMMENT '色彩、版型、风格、场合等',
  title VARCHAR(200),
  content TEXT,
  source VARCHAR(200),
  tags JSON,
  embedding_id VARCHAR(100) COMMENT 'Pinecone中的向量ID',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_category (category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='时尚知识库表';

-- ==================== 插入示例数据 ====================

-- 插入一些基础的时尚知识（示例）
INSERT INTO fashion_knowledge (id, category, title, content, tags) VALUES
(UUID(), '色彩', '冷暖色调判断', '冷色调肤色的特征：手腕内侧血管呈蓝色或紫色，适合银饰。暖色调肤色的特征：手腕内侧血管呈绿色，适合金饰。', JSON_ARRAY('肤色', '色彩理论')),
(UUID(), '体型', '沙漏型身材穿搭', '沙漏型身材特点：肩宽与臀宽相近，腰部明显收窄。适合：修身剪裁、腰带、V领、包臀裙。避免：过于宽松的衣服会掩盖身材优势。', JSON_ARRAY('体型', '沙漏型')),
(UUID(), '体型', '梨形身材穿搭', '梨形身材特点：肩窄臀宽，上半身纤细。适合：A字裙、阔腿裤、亮色上衣、肩部装饰。避免：紧身裤、臀部口袋装饰。', JSON_ARRAY('体型', '梨形')),
(UUID(), '场合', '婚礼穿搭礼仪', '参加婚礼的穿搭原则：避免纯白色（抢新娘风头）、避免全黑（过于庄重）。推荐：淡雅的粉色、蓝色、香槟色礼服。', JSON_ARRAY('场合', '婚礼')),
(UUID(), '风格', '优雅风格要素', '优雅风格的关键：简洁的剪裁、高质感面料、适度的露肤、精致的配饰。颜色以中性色为主，点缀一两个亮点。', JSON_ARRAY('风格', '优雅'));
