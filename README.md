# 失物招领模拟器 - 技术开发文档

## 1. 项目概述

### 1.1 项目信息

- **项目名称**: 失物招领模拟器
- **开发框架**: Python + Pygame
- **项目类型**: 课程设计
- **开发模式**: 迭代开发（基础版 → 进阶版）

### 1.2 游戏概述

玩家扮演失物招领处管理员，负责整理遗失物品并归还给前来认领的客人，通过提供服务获得积分。

------

## 2. 基础版本功能需求

### 2.1 核心功能清单

1. 游戏主菜单
   - 开始游戏
   - 保存游戏（进阶）
   - 退出游戏
   - 排行榜查询（进阶）
   - 地图选择（进阶）
   - 游戏设置（进阶）
2. 物品系统
   - 物品随机生成并出现在工作区
   - 物品可被拖拽移动
   - 物品具有分类属性（类型、颜色、大小等）
3. 客人系统
   - 客人定期出现
   - 客人提出物品需求
   - 客人具有耐心值机制
   - 正确归还物品后客人离开并给予积分
4. 交互系统
   - 鼠标拖拽物品
   - 点击选择物品
   - 将物品交给客人
5. UI系统
   - 显示当前金币
   - 显示客人需求
   - 显示客人耐心值

------

## 3. 技术架构设计

### 3.1 整体架构（设计模式）

```
游戏采用 状态模式 + MVC架构：

┌─────────────────────────────────────┐
│         GameManager (游戏管理器)      │
│    - 管理游戏状态切换                 │
│    - 协调各个系统                     │
└─────────────────────────────────────┘
                 │
    ┌────────────┼────────────┐
    ▼            ▼            ▼
┌─────────┐ ┌─────────┐ ┌─────────┐
│Menu     │ │Playing  │ │GameOver │
│State    │ │State    │ │State    │
└─────────┘ └─────────┘ └─────────┘

Playing State 内部：
┌──────────────────────────────────────┐
│           PlayingState               │
├──────────────────────────────────────┤
│  - ItemManager (物品管理器)           │
│  - CustomerManager (客人管理器)       │
│  - UIManager (UI管理器)               │
│  - InputHandler (输入处理器)          │
└──────────────────────────────────────┘
```

### 3.2 核心类设计

#### 3.2.1 游戏状态管理

python

```python
# game_manager.py
class GameManager:
    """游戏总管理器"""
    def __init__(self):
        self.screen = None
        self.clock = None
        self.current_state = None
        self.states = {}  # 存储所有状态
        
    def change_state(self, state_name):
        """切换游戏状态"""
        pass
        
    def run(self):
        """主游戏循环"""
        pass

# states/base_state.py
class GameState:
    """游戏状态基类"""
    def handle_events(self, events):
        pass
    
    def update(self, dt):
        pass
    
    def draw(self, screen):
        pass

# states/menu_state.py
class MenuState(GameState):
    """主菜单状态"""
    pass

# states/playing_state.py
class PlayingState(GameState):
    """游戏进行状态"""
    def __init__(self):
        self.item_manager = ItemManager()
        self.customer_manager = CustomerManager()
        self.ui_manager = UIManager()
        self.input_handler = InputHandler()
        self.score = 0
```

#### 3.2.2 物品系统设计

python

```python
# entities/item.py
class Item:
    """物品基类"""
    def __init__(self, item_type, color, size, position):
        self.item_type = item_type      # 物品类型（书、钱包、手机等）
        self.color = color              # 颜色（红、蓝、绿等）
        self.size = size                # 大小（小、中、大）
        self.position = position        # 当前位置 (x, y)
        self.rect = None                # 碰撞矩形
        self.image = None               # 物品图片
        self.is_dragging = False        # 是否正在被拖拽
        self.id = None                  # 唯一标识符
        
    def draw(self, screen):
        """绘制物品"""
        pass
    
    def update(self, mouse_pos):
        """更新物品状态（主要用于拖拽）"""
        pass
    
    def check_collision(self, point):
        """检查点击碰撞"""
        pass
    
    def matches(self, requirement):
        """检查是否匹配客人需求"""
        return (self.item_type == requirement['type'] and
                self.color == requirement['color'] and
                self.size == requirement['size'])

# managers/item_manager.py
class ItemManager:
    """物品管理器"""
    def __init__(self):
        self.items = []                 # 所有物品列表
        self.spawn_timer = 0            # 生成计时器
        self.spawn_interval = 3000      # 生成间隔（毫秒）
        self.max_items = 15             # 最大物品数量
        self.item_types = ['book', 'wallet', 'phone', 'keys', 'bag']
        self.colors = ['red', 'blue', 'green', 'yellow']
        self.sizes = ['small', 'medium', 'large']
        
    def spawn_item(self):
        """生成新物品"""
        pass
    
    def update(self, dt):
        """更新所有物品"""
        pass
    
    def draw(self, screen):
        """绘制所有物品"""
        pass
    
    def get_item_at(self, position):
        """获取指定位置的物品"""
        pass
    
    def remove_item(self, item):
        """移除物品"""
        pass
```

#### 3.2.3 客人系统设计

python

```python
# entities/customer.py
class Customer:
    """客人类"""
    def __init__(self, requirement):
        self.requirement = requirement  # 需求字典 {'type': 'book', 'color': 'red', 'size': 'small'}
        self.patience = 100             # 耐心值（0-100）
        self.patience_decrease_rate = 5 # 耐心下降速率（每秒）
        self.position = (50, 100)       # 客人位置
        self.image = None               # 客人图片
        self.rect = None                # 碰撞矩形
        self.status = 'waiting'         # 状态：waiting, satisfied, angry
        
    def update(self, dt):
        """更新客人状态（主要是耐心值）"""
        self.patience -= self.patience_decrease_rate * dt / 1000
        if self.patience <= 0:
            self.status = 'angry'
    
    def receive_item(self, item):
        """接收物品，检查是否匹配"""
        if item.matches(self.requirement):
            self.status = 'satisfied'
            return True
        return False
    
    def draw(self, screen):
        """绘制客人"""
        pass

# managers/customer_manager.py
class CustomerManager:
    """客人管理器"""
    def __init__(self):
        self.customers = []             # 当前客人列表
        self.spawn_timer = 0            # 生成计时器
        self.spawn_interval = 8000      # 生成间隔（毫秒）
        self.max_customers = 3          # 最大同时客人数
        
    def spawn_customer(self, available_items):
        """生成新客人（需求基于现有物品）"""
        pass
    
    def update(self, dt):
        """更新所有客人"""
        pass
    
    def draw(self, screen):
        """绘制所有客人"""
        pass
    
    def try_give_item(self, item):
        """尝试将物品给客人"""
        pass
    
    def remove_customer(self, customer):
        """移除客人"""
        pass
```

#### 3.2.4 输入处理系统

python

```python
# systems/input_handler.py
class InputHandler:
    """输入处理器"""
    def __init__(self):
        self.dragging_item = None       # 当前拖拽的物品
        self.mouse_offset = (0, 0)      # 鼠标偏移
        
    def handle_mouse_down(self, pos, item_manager):
        """处理鼠标按下事件"""
        item = item_manager.get_item_at(pos)
        if item:
            self.dragging_item = item
            item.is_dragging = True
            self.mouse_offset = (pos[0] - item.position[0],
                                pos[1] - item.position[1])
    
    def handle_mouse_up(self, pos, customer_manager):
        """处理鼠标释放事件"""
        if self.dragging_item:
            # 检查是否在客人区域
            result = customer_manager.try_give_item(self.dragging_item)
            self.dragging_item.is_dragging = False
            self.dragging_item = None
            return result
        return None
    
    def handle_mouse_motion(self, pos):
        """处理鼠标移动事件"""
        if self.dragging_item:
            self.dragging_item.position = (
                pos[0] - self.mouse_offset[0],
                pos[1] - self.mouse_offset[1]
            )
```

#### 3.2.5 UI系统设计

python

```python
# managers/ui_manager.py
class UIManager:
    """UI管理器"""
    def __init__(self):
        self.font = None
        self.score_position = (10, 10)
        self.customer_info_position = (10, 50)
        
    def draw_score(self, screen, score):
        """绘制积分"""
        pass
    
    def draw_customer_info(self, screen, customer):
        """绘制客人需求和耐心值"""
        pass
    
    def draw_game_area(self, screen):
        """绘制游戏区域（工作台、客人区等）"""
        pass
```

------

## 4. 游戏数据配置

### 4.1 配置文件设计

python

```python
# config/game_config.py
class GameConfig:
    """游戏配置"""
    # 窗口设置
    SCREEN_WIDTH = 1280
    SCREEN_HEIGHT = 720
    FPS = 60
    
    # 游戏区域
    WORK_AREA = pygame.Rect(300, 100, 900, 500)  # 工作区域
    CUSTOMER_AREA = pygame.Rect(50, 100, 200, 500)  # 客人区域
    
    # 物品配置
    ITEM_TYPES = ['book', 'wallet', 'phone', 'keys', 'bag']
    ITEM_COLORS = ['red', 'blue', 'green', 'yellow']
    ITEM_SIZES = ['small', 'medium', 'large']
    MAX_ITEMS = 15
    ITEM_SPAWN_INTERVAL = 3000  # 毫秒
    
    # 客人配置
    MAX_CUSTOMERS = 3
    CUSTOMER_SPAWN_INTERVAL = 8000
    PATIENCE_MAX = 100
    PATIENCE_DECREASE_RATE = 5  # 每秒
    
    # 积分配置
    CORRECT_ITEM_SCORE = 10
    PATIENCE_BONUS_MULTIPLIER = 0.1  # 耐心值加成
```

### 4.2 资源路径配置

python

```python
# config/resource_paths.py
class ResourcePaths:
    """资源路径"""
    # 图片资源
    IMAGES = {
        'items': {
            'book': 'assets/images/items/book.png',
            'wallet': 'assets/images/items/wallet.png',
            # ...
        },
        'customers': {
            'customer1': 'assets/images/customers/customer1.png',
            # ...
        },
        'ui': {
            'background': 'assets/images/ui/background.png',
            'button': 'assets/images/ui/button.png',
        }
    }
    
    # 字体资源
    FONTS = {
        'main': 'assets/fonts/main.ttf',
    }
```

------

## 5. 项目文件结构

```
lost_and_found_simulator/
│
├── main.py                     # 游戏入口
├── game_manager.py             # 游戏管理器
│
├── config/                     # 配置文件
│   ├── __init__.py
│   ├── game_config.py          # 游戏配置
│   └── resource_paths.py       # 资源路径
│
├── states/                     # 游戏状态
│   ├── __init__.py
│   ├── base_state.py           # 状态基类
│   ├── menu_state.py           # 菜单状态
│   ├── playing_state.py        # 游戏状态
│   └── game_over_state.py      # 游戏结束状态
│
├── entities/                   # 游戏实体
│   ├── __init__.py
│   ├── item.py                 # 物品类
│   └── customer.py             # 客人类
│
├── managers/                   # 管理器
│   ├── __init__.py
│   ├── item_manager.py         # 物品管理器
│   ├── customer_manager.py     # 客人管理器
│   └── ui_manager.py           # UI管理器
│
├── systems/                    # 游戏系统
│   ├── __init__.py
│   ├── input_handler.py        # 输入处理
│   └── resource_manager.py     # 资源管理器
│
├── utils/                      # 工具类
│   ├── __init__.py
│   └── helpers.py              # 辅助函数
│
└── assets/                     # 资源文件
    ├── images/
    │   ├── items/
    │   ├── customers/
    │   └── ui/
    ├── fonts/
    └── sounds/
```

------

## 6. 核心游戏流程

### 6.1 游戏主循环

python

```python
# 伪代码
while game_running:
    # 1. 事件处理
    events = pygame.event.get()
    current_state.handle_events(events)
    
    # 2. 游戏逻辑更新
    dt = clock.tick(FPS)
    current_state.update(dt)
    
    # 3. 渲染
    screen.fill(BACKGROUND_COLOR)
    current_state.draw(screen)
    pygame.display.flip()
```

### 6.2 Playing State 循环逻辑

python

```python
# states/playing_state.py 的 update 方法伪代码

def update(self, dt):
    # 1. 更新物品管理器（生成新物品）
    self.item_manager.update(dt)
    
    # 2. 更新客人管理器（生成新客人，更新耐心值）
    self.customer_manager.update(dt)
    
    # 3. 检查客人状态
    for customer in self.customer_manager.customers:
        if customer.status == 'satisfied':
            # 增加积分
            bonus = customer.patience * PATIENCE_BONUS_MULTIPLIER
            self.score += CORRECT_ITEM_SCORE + bonus
            # 移除客人
            self.customer_manager.remove_customer(customer)
            
        elif customer.status == 'angry':
            # 客人生气离开（可以扣分或其他惩罚）
            self.customer_manager.remove_customer(customer)
```

------

## 7. 碰撞检测和交互逻辑

### 7.1 物品拖拽碰撞

python

```python
# 鼠标点击时检测碰撞
def handle_mouse_down(pos):
    for item in reversed(items):  # 从上往下检测
        if item.rect.collidepoint(pos):
            return item
    return None
```

### 7.2 物品交给客人碰撞

python

```python
# 鼠标释放时检测
def handle_mouse_up(pos, item):
    for customer in customers:
        if customer.rect.collidepoint(pos):
            return customer.receive_item(item)
    return False
```

------

## 8. 进阶版本扩展设计

### 8.1 扩展模块接口

为了保证解耦性，设计以下扩展接口：

python

```python
# 特殊处理系统（进阶版）
class SpecialActionSystem:
    """特殊动作系统（擦拭、包装等）"""
    def __init__(self):
        self.actions = []  # 可用动作列表
        
    def register_action(self, action):
        """注册新动作"""
        pass
    
    def apply_action(self, item, action_type):
        """对物品应用特殊动作"""
        pass

# 事件系统（进阶版）
class EventSystem:
    """游戏事件系统（小偷、特殊客人等）"""
    def __init__(self):
        self.events = []
        
    def register_event(self, event_type, callback):
        """注册事件"""
        pass
    
    def trigger_event(self, event_type):
        """触发事件"""
        pass

# 排行榜系统（进阶版）
class LeaderboardSystem:
    """排行榜系统"""
    def __init__(self):
        self.scores = []
        
    def save_score(self, player_name, score):
        """保存分数"""
        pass
    
    def load_leaderboard(self):
        """加载排行榜"""
        pass
```

### 8.2 扩展集成方式

python

```python
# 在 PlayingState 中预留扩展接口
class PlayingState(GameState):
    def __init__(self):
        # 基础系统
        self.item_manager = ItemManager()
        self.customer_manager = CustomerManager()
        
        # 扩展系统（可选加载）
        self.special_action_system = None
        self.event_system = None
        
    def enable_special_actions(self):
        """启用特殊动作系统"""
        self.special_action_system = SpecialActionSystem()
        
    def enable_events(self):
        """启用事件系统"""
        self.event_system = EventSystem()
```

------

## 9. 开发计划

### 9.1 第一阶段：基础框架（1-2周）

-  搭建项目结构
-  实现游戏状态管理器
-  实现主菜单
-  创建基础UI框架

### 9.2 第二阶段：核心功能（2-3周）

-  实现物品系统
  -  Item 类
  -  ItemManager
  -  物品生成逻辑
-  实现客人系统
  -  Customer 类
  -  CustomerManager
  -  需求匹配逻辑
-  实现拖拽交互
  -  InputHandler
  -  碰撞检测

### 9.3 第三阶段：游戏逻辑（1-2周）

-  积分系统
-  耐心值机制
-  游戏结束条件
-  UI完善

### 9.4 第四阶段：测试优化（1周）

-  功能测试
-  平衡性调整
-  Bug修复
-  性能优化

### 9.5 第五阶段：进阶功能（可选，2-3周）

-  特殊动作系统
-  事件系统（小偷等）
-  排行榜系统
-  存档系统

------

## 10. 技术难点及解决方案

### 10.1 物品堆叠和Z轴顺序

**问题**: 物品重叠时如何确定绘制和点击顺序

**解决方案**:

- 使用列表维护物品，最后添加的在最上层
- 点击检测时从列表末尾开始遍历
- 拖拽时将物品移到列表末尾

### 10.2 客人需求生成

**问题**: 如何保证客人需求的物品确实存在

**解决方案**:

- 生成客人时，从现有物品中随机选择一个作为需求模板
- 或者先生成需求，再生成对应物品

### 10.3 性能优化

**问题**: 大量物品时性能下降

**解决方案**:

- 限制最大物品数量
- 使用 pygame.sprite.Group 进行批量管理
- 只更新屏幕上可见的物品

------

## 11. 测试计划

### 11.1 单元测试

- 物品匹配逻辑测试
- 碰撞检测测试
- 积分计算测试

### 11.2 集成测试

- 完整游戏流程测试
- 状态切换测试
- 多客人同时处理测试

### 11.3 用户体验测试

- 操作流畅性
- UI清晰度
- 难度平衡

------

## 12. 注意事项

1. **代码规范**: 遵循 PEP 8 规范
2. **注释**: 关键逻辑添加中文注释
3. **版本控制**: 使用 Git 管理代码
4. **资源管理**: 提前准备或绘制所需图片素材
5. **配置分离**: 游戏参数通过配置文件管理，便于调试

------

## 13. 参考资源

- Pygame 官方文档: https://www.pygame.org/docs/
- Python 游戏开发教程
- 游戏设计模式参考

------

**文档版本**: v1.0
 **最后更新**: 2025-11-22