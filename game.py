# simple_game.py - 简化游戏逻辑（注释中文，代码英文）
import pygame
import random


class Item:
    """物品类 - 代表一个可拖拽的失物"""

    def __init__(self, item_type, color, start_pos, end_pos):
        self.item_type = item_type  # 物品类型: 'book', 'phone', 'keys'
        self.color = color  # 物品颜色: 'red', 'blue', 'green'
        self.position = list(start_pos)  # 当前位置 [x, y]
        self.start_pos = start_pos  # 起始位置（屏幕外）
        self.end_pos = end_pos  # 目标位置（传送带上）
        self.size = 60  # 物品显示大小

        # 动画相关属性
        self.is_animating = True  # 是否正在播放进入动画
        self.animation_speed = 4  # 动画移动速度（像素/帧）

        # 拖拽相关属性
        self.is_dragging = False  # 是否正在被拖拽
        self.rect = pygame.Rect(0, 0, self.size, self.size)  # 碰撞检测矩形
        self.update_rect()  # 初始化矩形位置

    def update_rect(self):
        """更新碰撞矩形的位置，使其中心与物品位置对齐"""
        self.rect.center = self.position

    def animate_entry(self):
        """
        播放物品进入动画
        物品从屏幕外滑动到传送带区域
        使用线性插值实现平滑移动
        """
        if not self.is_animating:
            return

        # 计算当前位置到目标位置的向量
        dx = self.end_pos[0] - self.position[0]
        dy = self.end_pos[1] - self.position[1]
        distance = (dx ** 2 + dy ** 2) ** 0.5  # 计算距离

        if distance < 5:  # 距离小于5像素时认为到达目标
            self.position = list(self.end_pos)
            self.is_animating = False
            print(f"{self.item_type} arrived at conveyor belt")
        else:
            # 按照固定速度向目标移动
            move_distance = min(self.animation_speed, distance)
            ratio = move_distance / distance
            self.position[0] += dx * ratio
            self.position[1] += dy * ratio

        self.update_rect()

    def draw(self, screen):
        """
        绘制物品到屏幕
        物品显示为带颜色的方块，上面写着类型和颜色
        """
        # 颜色映射表
        color_map = {
            'red': (255, 100, 100),
            'blue': (100, 150, 255),
            'green': (100, 255, 150),
        }
        color = color_map.get(self.color, (150, 150, 150))

        # 绘制物品方块
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, (0, 0, 0), self.rect, 3)  # 黑色边框

        # 绘制物品信息文字
        font = pygame.font.Font(None, 20)
        type_text = font.render(self.item_type, True, (0, 0, 0))
        color_text = font.render(self.color, True, (0, 0, 0))

        # 文字居中显示
        screen.blit(type_text, (self.rect.centerx - type_text.get_width() // 2,
                                self.rect.centery - 15))
        screen.blit(color_text, (self.rect.centerx - color_text.get_width() // 2,
                                 self.rect.centery + 5))

    def matches(self, required_type, required_color):
        """
        检查物品是否匹配客人的需求
        返回: True 如果类型和颜色都匹配，否则 False
        """
        return self.item_type == required_type and self.color == required_color


class Customer:
    """客人类 - 代表一个有需求的客人"""

    def __init__(self, required_type, required_color):
        self.required_type = required_type  # 需要的物品类型
        self.required_color = required_color  # 需要的物品颜色
        self.position = (850, 180)  # 客人显示位置（绿色区域）
        self.receive_area = pygame.Rect(450, 0, 1000, 335)  # 接收物品的区域（整个绿色区域）
        self.is_satisfied = False  # 客人是否已满意

        # 耐心值系统
        self.patience = 100.0  # 当前耐心值（0-100）
        self.max_patience = 100.0  # 最大耐心值
        self.patience_decrease_rate = 5.0  # 耐心值每秒下降速度
        self.is_angry = False  # 客人是否生气离开

    def update(self, dt):
        """
        更新客人状态（主要是耐心值）
        参数: dt - 距离上一帧的时间（毫秒）
        """
        if self.is_satisfied or self.is_angry:
            return

        # 耐心值随时间减少
        self.patience -= self.patience_decrease_rate * (dt / 1000.0)

        # 耐心值耗尽，客人生气
        if self.patience <= 0:
            self.patience = 0
            self.is_angry = True
            print("Customer is angry and left!")

    def try_receive_item(self, item, mouse_pos):
        """
        尝试接收玩家给的物品
        参数:
            item: 玩家拖拽的物品
            mouse_pos: 鼠标释放时的位置
        返回:
            True: 物品正确，客人满意
            False: 物品错误，客人不满意
            None: 鼠标不在接收区域
        """
        if self.receive_area.collidepoint(mouse_pos):
            if item.matches(self.required_type, self.required_color):
                self.is_satisfied = True
                print(f"Customer received: {item.item_type} {item.color} - Correct!")
                return True
            else:
                print(f"Wrong item! I need {self.required_type} {self.required_color}")
                return False
        return None

    def draw(self, screen):
        """绘制客人和需求气泡到屏幕"""
        if self.is_satisfied:
            # 客人满意后显示笑脸
            font = pygame.font.Font(None, 72)
            text = font.render(":)", True, (255, 255, 255))
            screen.blit(text, (self.position[0] - 30, self.position[1] - 30))
            return

        if self.is_angry:
            # 客人生气后显示愤怒表情
            font = pygame.font.Font(None, 72)
            text = font.render(">:(", True, (255, 100, 100))
            screen.blit(text, (self.position[0] - 35, self.position[1] - 30))

            # 显示"Left angry"文字
            angry_font = pygame.font.Font(None, 32)
            angry_text = angry_font.render("Left angry!", True, (255, 100, 100))
            screen.blit(angry_text, (self.position[0] - 70, self.position[1] + 50))
            return

        # 绘制客人头像（简单的笑脸）
        pygame.draw.circle(screen, (255, 220, 180), self.position, 50)  # 脸
        pygame.draw.circle(screen, (255, 255, 255), self.position, 50, 4)  # 边框

        # 绘制眼睛
        pygame.draw.circle(screen, (50, 50, 50), (self.position[0] - 18, self.position[1] - 15), 6)
        pygame.draw.circle(screen, (50, 50, 50), (self.position[0] + 18, self.position[1] - 15), 6)

        # 绘制嘴巴（弧线）
        pygame.draw.arc(screen, (50, 50, 50),
                        (self.position[0] - 25, self.position[1], 50, 25),
                        3.14, 0, 4)

        # 绘制需求气泡
        bubble_rect = pygame.Rect(self.position[0] + 60, self.position[1] - 80, 160, 100)
        pygame.draw.rect(screen, (255, 255, 255), bubble_rect, border_radius=15)
        pygame.draw.rect(screen, (50, 50, 50), bubble_rect, 3, border_radius=15)

        # 绘制需求文字
        font_title = pygame.font.Font(None, 24)
        font_req = pygame.font.Font(None, 32)

        title = font_title.render("I need:", True, (100, 100, 100))
        req1 = font_req.render(self.required_type, True, (0, 0, 0))
        req2 = font_req.render(self.required_color, True, (0, 0, 0))

        # 居中显示需求文字
        screen.blit(title, (bubble_rect.centerx - title.get_width() // 2, bubble_rect.top + 10))
        screen.blit(req1, (bubble_rect.centerx - req1.get_width() // 2, bubble_rect.top + 35))
        screen.blit(req2, (bubble_rect.centerx - req2.get_width() // 2, bubble_rect.top + 65))

        # 绘制耐心值条
        patience_bar_bg = pygame.Rect(self.position[0] - 60, self.position[1] + 60, 120, 15)
        patience_bar_fg = pygame.Rect(self.position[0] - 60, self.position[1] + 60,
                                      int(120 * (self.patience / self.max_patience)), 15)

        # 根据耐心值改变颜色（绿->黄->红）
        if self.patience > 60:
            patience_color = (100, 255, 100)  # 绿色
        elif self.patience > 30:
            patience_color = (255, 255, 100)  # 黄色
        else:
            patience_color = (255, 100, 100)  # 红色

        pygame.draw.rect(screen, (100, 100, 100), patience_bar_bg)  # 背景灰色
        pygame.draw.rect(screen, patience_color, patience_bar_fg)  # 前景彩色
        pygame.draw.rect(screen, (0, 0, 0), patience_bar_bg, 2)  # 边框

        # 显示耐心值数字
        patience_font = pygame.font.Font(None, 20)
        patience_text = patience_font.render(f"{int(self.patience)}%", True, (0, 0, 0))
        screen.blit(patience_text, (self.position[0] - 15, self.position[1] + 78))


class SimpleGame:
    """游戏主类 - 管理游戏的所有逻辑和渲染"""

    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.Font(None, 36)

        # 定义三个游戏区域（根据玩家设计的布局）
        self.conveyor_area = pygame.Rect(0, 0, 450, 720)  # 左侧红色区域：传送带
        self.customer_area = pygame.Rect(450, 0, 1000, 335)  # 右上绿色区域：客人
        self.desk_area = pygame.Rect(450, 335, 1000, 385)  # 右下蓝色区域：桌子

        # 游戏状态机
        # 状态: "animating" -> "playing" -> "success"/"failed" -> (重置回 "animating")
        self.state = "animating"

        # 拖拽相关变量
        self.dragging_item = None  # 当前正在拖拽的物品（None表示没有拖拽）
        self.mouse_offset = (0, 0)  # 鼠标点击位置相对物品中心的偏移

        # 创建游戏对象
        self.items = self.create_items()  # 创建3个物品
        self.customer = self.create_customer()  # 创建1个客人

        # UI消息系统
        self.message = "Items flying to conveyor belt..."  # 当前显示的消息
        self.message_timer = 0  # 消息显示计时器（毫秒）
        self.success_timer = 0  # 成功后的延迟计时器
        self.failed_timer = 0  # 失败后的延迟计时器

    def create_items(self):
        """
        创建3个物品，每个物品有不同的类型和颜色
        物品会从屏幕左侧外面飞入到传送带区域
        返回: 物品列表
        """
        items = []
        item_configs = [
            ('book', 'red'),
            ('phone', 'blue'),
            ('keys', 'green'),
        ]

        # 为每个物品设置起始和结束位置
        for i, (item_type, color) in enumerate(item_configs):
            start_pos = (-100, 100 + i * 50)  # 起始位置在屏幕左侧外面
            end_pos = (220, 200 + i * 150)  # 结束位置在传送带区域内，垂直排列
            item = Item(item_type, color, start_pos, end_pos)
            items.append(item)

        return items

    def create_customer(self):
        """
        创建一个客人，随机选择一个物品作为需求
        返回: Customer对象
        """
        required_item = random.choice(self.items)  # 随机选择一个物品
        customer = Customer(required_item.item_type, required_item.color)
        print(f"New customer needs: {customer.required_type} {customer.required_color}")
        return customer

    def handle_event(self, event):
        """
        处理pygame事件（鼠标点击、移动、释放）
        参数: event - pygame事件对象
        """
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.handle_mouse_down(event.pos)
        elif event.type == pygame.MOUSEBUTTONUP:
            self.handle_mouse_up(event.pos)
        elif event.type == pygame.MOUSEMOTION:
            self.handle_mouse_motion(event.pos)

    def handle_mouse_down(self, pos):
        """
        处理鼠标按下事件
        检查是否点击了某个物品，如果是则开始拖拽
        """
        if self.state != "playing":  # 只有在playing状态才能拖拽
            return

        # 从上往下检测物品（后绘制的物品在上层）
        for item in reversed(self.items):
            # 物品必须不在动画中且被点击
            if not item.is_animating and item.rect.collidepoint(pos):
                self.dragging_item = item
                item.is_dragging = True
                # 计算鼠标点击位置相对物品中心的偏移
                self.mouse_offset = (
                    pos[0] - item.position[0],
                    pos[1] - item.position[1]
                )
                print(f"Start dragging: {item.item_type}")
                break  # 只拖拽最上层的物品

    def handle_mouse_motion(self, pos):
        """
        处理鼠标移动事件
        如果正在拖拽物品，更新物品位置跟随鼠标
        """
        if self.dragging_item:
            # 物品位置 = 鼠标位置 - 偏移量
            self.dragging_item.position[0] = pos[0] - self.mouse_offset[0]
            self.dragging_item.position[1] = pos[1] - self.mouse_offset[1]
            self.dragging_item.update_rect()

    def handle_mouse_up(self, pos):
        """
        处理鼠标释放事件
        检查物品释放的位置，决定后续行为：
        - 如果在客人区域：尝试交付给客人
        - 如果在桌子区域：放在桌子上
        - 其他位置：保持在当前位置
        """
        if not self.dragging_item:
            return

        item = self.dragging_item
        item.is_dragging = False

        print(f"Released {item.item_type} at {pos}")

        # 检查释放位置在哪个区域
        if self.customer_area.collidepoint(pos):
            # 在客人区域释放，尝试交付
            result = self.customer.try_receive_item(item, pos)

            if result == True:
                # 交付成功！移除物品，准备重置游戏
                self.items.remove(item)
                self.state = "success"
                self.message = "Great! Customer is satisfied!"
                self.success_timer = 2000  # 2秒后重置
                print("Delivery successful!")
            elif result == False:
                # 交付失败，物品错误
                self.message = "Wrong item!"
                self.message_timer = 2000
                print("Wrong item delivered!")

        elif self.desk_area.collidepoint(pos):
            # 在桌子区域释放，物品留在桌子上
            print(f"{item.item_type} placed on desk")
            self.message = "Item placed on desk"
            self.message_timer = 1000

        else:
            # 在其他位置释放
            print(f"{item.item_type} dropped at current position")

        self.dragging_item = None

    def update(self, dt):
        """
        更新游戏逻辑
        参数: dt - 距离上一帧的时间（毫秒）
        """
        # 状态1: animating - 播放物品进入动画
        if self.state == "animating":
            all_done = True
            for item in self.items:
                if item.is_animating:
                    item.animate_entry()
                    all_done = False

            # 所有物品动画完成，切换到playing状态
            if all_done:
                self.state = "playing"
                self.message = "Drag items to desk, then give to customer!"
                print("All items ready, game start!")

        # 状态2: playing - 游戏进行中，更新客人耐心值
        elif self.state == "playing":
            self.customer.update(dt)

            # 检查客人是否生气离开
            if self.customer.is_angry:
                self.state = "failed"
                self.message = "Customer left angry! You failed!"
                self.failed_timer = 3000  # 3秒后重置
                print("Game failed! Customer left angry!")

        # 更新消息计时器（用于临时消息）
        if self.message_timer > 0:
            self.message_timer -= dt
            if self.message_timer <= 0:
                if self.state == "playing":
                    self.message = "Drag items to desk, then give to customer!"

        # 状态3: success - 成功后延迟重置
        if self.state == "success":
            self.success_timer -= dt
            if self.success_timer <= 0:
                self.reset_game()

        # 状态4: failed - 失败后延迟重置
        if self.state == "failed":
            self.failed_timer -= dt
            if self.failed_timer <= 0:
                self.reset_game()

    def reset_game(self):
        """
        重置游戏到初始状态
        创建新的物品和客人，开始新一轮
        """
        print("=== Game Reset ===")
        self.items = self.create_items()
        self.customer = self.create_customer()
        self.state = "animating"
        self.message = "New customer! Items flying in..."
        self.dragging_item = None
        self.success_timer = 0
        self.failed_timer = 0

    def draw(self):
        """绘制整个游戏画面"""
        # 背景色
        self.screen.fill((240, 240, 240))

        # 1. 绘制传送带区域（左侧红色）
        pygame.draw.rect(self.screen, (220, 80, 80), self.conveyor_area)
        pygame.draw.rect(self.screen, (150, 50, 50), self.conveyor_area, 5)

        label_font = pygame.font.Font(None, 48)
        conveyor_label1 = label_font.render("Conveyor Belt", True, (255, 255, 255))
        conveyor_label2 = label_font.render("Items fly here", True, (255, 255, 255))
        self.screen.blit(conveyor_label1, (self.conveyor_area.centerx - 120, 50))
        self.screen.blit(conveyor_label2, (self.conveyor_area.centerx - 110, 100))

        # 2. 绘制客人区域（右上绿色）
        pygame.draw.rect(self.screen, (100, 200, 120), self.customer_area)
        pygame.draw.rect(self.screen, (70, 150, 90), self.customer_area, 5)

        customer_label = label_font.render("Customer Area", True, (255, 255, 255))
        self.screen.blit(customer_label, (self.customer_area.centerx - 130, 20))

        # 3. 绘制桌子区域（右下蓝色）
        pygame.draw.rect(self.screen, (80, 150, 220), self.desk_area)
        pygame.draw.rect(self.screen, (50, 100, 180), self.desk_area, 5)

        desk_label1 = label_font.render("Desk Area", True, (255, 255, 255))
        desk_label2 = label_font.render("Drag items here to organize", True, (255, 255, 255))
        self.screen.blit(desk_label1, (self.desk_area.centerx - 90, self.desk_area.centery - 40))
        self.screen.blit(desk_label2, (self.desk_area.centerx - 240, self.desk_area.centery + 10))

        # 4. 绘制客人
        self.customer.draw(self.screen)

        # 5. 绘制所有物品
        for item in self.items:
            item.draw(self.screen)

        # 6. 绘制顶部消息
        message_surface = self.font.render(self.message, True, (255, 255, 255))
        message_rect = message_surface.get_rect(center=(900, 280))
        # 消息背景框
        bg_rect = message_rect.inflate(40, 20)
        pygame.draw.rect(self.screen, (50, 50, 50), bg_rect, border_radius=10)
        self.screen.blit(message_surface, message_rect)

        # 7. 绘制左下角状态信息（调试用）
        state_font = pygame.font.Font(None, 28)
        state_text = f"State: {self.state}"
        state_surface = state_font.render(state_text, True, (255, 255, 255))
        self.screen.blit(state_surface, (15, 680))

        items_text = f"Items: {len(self.items)}"
        items_surface = state_font.render(items_text, True, (255, 255, 255))
        self.screen.blit(items_surface, (200, 680))