-- AI穿搭助手数据库表结构
-- 在Supabase中执行此脚本

-- 启用UUID扩展
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ==================== 用户表 ====================

-- 用户基本信息表
CREATE TABLE IF NOT EXISTS users (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  email VARCHAR(255) UNIQUE NOT NULL,
  name VARCHAR(100),
  avatar_url TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 用户资料表
CREATE TABLE IF NOT EXISTS user_profiles (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES users(id) ON DELETE CASCADE,
  body_type VARCHAR(50),  -- 梨形、沙漏型、苹果型、矩形、倒三角
  skin_tone VARCHAR(50),  -- 冷色调、暖色调、中性色调
  height DECIMAL(5,2),    -- 身高（cm）
  weight DECIMAL(5,2),    -- 体重（kg）
  measurements JSONB,     -- 三围等详细数据 {"bust": 90, "waist": 70, "hip": 95}
  preferences JSONB,      -- 风格偏好 {"styles": ["优雅", "休闲"], "colors": ["黑色", "白色"]}
  budget_range VARCHAR(50), -- 预算范围
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  UNIQUE(user_id)
);

-- ==================== 衣橱表 ====================

-- 数字衣橱表
CREATE TABLE IF NOT EXISTS wardrobe_items (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES users(id) ON DELETE CASCADE,
  type VARCHAR(50) NOT NULL,  -- 上衣、裤子、裙子、连衣裙、外套等
  sub_type VARCHAR(50),       -- 具体类型：T恤、衬衫、牛仔裤等
  style VARCHAR(50),          -- 休闲、正式、运动、优雅等
  color VARCHAR(50),
  material VARCHAR(50),
  brand VARCHAR(100),
  purchase_date DATE,
  price DECIMAL(10,2),
  image_url TEXT,
  tags TEXT[],                -- 标签数组
  wear_count INTEGER DEFAULT 0,
  last_worn_at TIMESTAMP WITH TIME ZONE,
  notes TEXT,                 -- 用户备注
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ==================== 咨询会话表 ====================

-- 咨询会话表
CREATE TABLE IF NOT EXISTS consultation_sessions (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES users(id) ON DELETE CASCADE,
  occasion VARCHAR(100),      -- 场合：婚礼、面试、约会等
  requirements TEXT,          -- 用户需求描述
  weather_data JSONB,         -- 天气信息
  conversation_history JSONB, -- 对话记录
  visual_analyses JSONB,      -- 视觉分析结果数组
  recommendations JSONB,      -- 推荐方案
  satisfaction_score INTEGER CHECK (satisfaction_score >= 1 AND satisfaction_score <= 5), -- 满意度评分（1-5）
  feedback TEXT,              -- 用户反馈
  duration_seconds INTEGER,   -- 咨询时长
  api_cost DECIMAL(10,4),     -- 本次咨询的API成本
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  completed_at TIMESTAMP WITH TIME ZONE
);

-- ==================== 穿搭方案表 ====================

-- 穿搭方案表
CREATE TABLE IF NOT EXISTS outfit_plans (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES users(id) ON DELETE CASCADE,
  session_id UUID REFERENCES consultation_sessions(id),
  name VARCHAR(100),          -- 方案名称
  occasion VARCHAR(100),      -- 场合
  items JSONB,                -- 包含的单品ID数组 [{"wardrobe_id": "xxx", "type": "上衣"}]
  accessories JSONB,          -- 配饰建议 [{"type": "项链", "suggestion": "金色细链"}]
  styling_tips TEXT,          -- 穿搭技巧
  image_url TEXT,             -- 方案效果图
  is_favorite BOOLEAN DEFAULT FALSE,
  wear_count INTEGER DEFAULT 0,
  last_worn_at TIMESTAMP WITH TIME ZONE,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ==================== 知识库表 ====================

-- 时尚知识库表（用于RAG）
CREATE TABLE IF NOT EXISTS fashion_knowledge (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  category VARCHAR(50),       -- 色彩、版型、风格、场合等
  title VARCHAR(200),
  content TEXT,
  source VARCHAR(200),
  tags TEXT[],
  embedding_id VARCHAR(100),  -- Pinecone中的向量ID
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ==================== 创建索引 ====================

CREATE INDEX IF NOT EXISTS idx_wardrobe_user ON wardrobe_items(user_id);
CREATE INDEX IF NOT EXISTS idx_wardrobe_type ON wardrobe_items(type);
CREATE INDEX IF NOT EXISTS idx_sessions_user ON consultation_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_sessions_created ON consultation_sessions(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_outfits_user ON outfit_plans(user_id);
CREATE INDEX IF NOT EXISTS idx_outfits_favorite ON outfit_plans(is_favorite) WHERE is_favorite = TRUE;
CREATE INDEX IF NOT EXISTS idx_knowledge_category ON fashion_knowledge(category);

-- ==================== 创建更新时间触发器 ====================

-- 创建更新时间戳函数
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 为需要的表添加触发器
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_user_profiles_updated_at BEFORE UPDATE ON user_profiles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_wardrobe_items_updated_at BEFORE UPDATE ON wardrobe_items
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ==================== 插入示例数据 ====================

-- 插入一些基础的时尚知识（示例）
INSERT INTO fashion_knowledge (category, title, content, tags) VALUES
('色彩', '冷暖色调判断', '冷色调肤色的特征：手腕内侧血管呈蓝色或紫色，适合银饰。暖色调肤色的特征：手腕内侧血管呈绿色，适合金饰。', ARRAY['肤色', '色彩理论']),
('体型', '沙漏型身材穿搭', '沙漏型身材特点：肩宽与臀宽相近，腰部明显收窄。适合：修身剪裁、腰带、V领、包臀裙。避免：过于宽松的衣服会掩盖身材优势。', ARRAY['体型', '沙漏型']),
('体型', '梨形身材穿搭', '梨形身材特点：肩窄臀宽，上半身纤细。适合：A字裙、阔腿裤、亮色上衣、肩部装饰。避免：紧身裤、臀部口袋装饰。', ARRAY['体型', '梨形']),
('场合', '婚礼穿搭礼仪', '参加婚礼的穿搭原则：避免纯白色（抢新娘风头）、避免全黑（过于庄重）。推荐：淡雅的粉色、蓝色、香槟色礼服。', ARRAY['场合', '婚礼']),
('风格', '优雅风格要素', '优雅风格的关键：简洁的剪裁、高质感面料、适度的露肤、精致的配饰。颜色以中性色为主，点缀一两个亮点。', ARRAY['风格', '优雅']);

COMMENT ON TABLE users IS '用户基本信息表';
COMMENT ON TABLE user_profiles IS '用户详细资料表';
COMMENT ON TABLE wardrobe_items IS '用户数字衣橱表';
COMMENT ON TABLE consultation_sessions IS '咨询会话记录表';
COMMENT ON TABLE outfit_plans IS '穿搭方案表';
COMMENT ON TABLE fashion_knowledge IS '时尚知识库表';
