按# XianyuBoot - 游戏自动化助手

基于 Airtest Project + CustomTkinter + Threading + PyInstaller 的游戏自动化框架

## 项目结构

```
XianyuBoot/
├── core/                      # 核心功能模块
│   ├── device_manager.py     # 设备管理
│   ├── image_operator.py     # 图像识别操作
│   ├── thread_controller.py  # 线程控制
│   └── task_scheduler.py     # 任务调度器
├── utils/                     # 工具类
│   ├── config_manager.py     # 配置管理
│   ├── logger.py             # 日志工具
│   └── exception_handler.py  # 异常处理
├── gui/                       # GUI 界面
│   ├── gui_base.py           # GUI 基类
│   └── main_window.py        # 主窗口
├── config/                    # 配置文件目录
├── images/                    # 图像资源目录
├── logs/                      # 日志目录
├── main.py                    # 主入口
└── requirements.txt           # 依赖包列表
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 1. 运行程序

```bash
python main.py
```

### 2. 连接模拟器

1. **启动夜神模拟器**
2. 在 GUI 界面中输入端口号（默认：62001）
3. 点击"连接设备"按钮
4. 连接成功后状态指示灯会变绿

**支持的 ADB 来源：**
- 项目中的 `platform-tools` 目录（推荐）
- 系统环境变量的 ADB
- 夜神模拟器自带的 `nox_adb.exe`

### 3. 启动咸鱼之王

1. 确保设备已连接
2. 点击"开始任务"按钮
3. 程序会自动启动咸鱼之王 APP（包名：org.cocos2dx.javascript）
4. 如果应用已在运行，会弹出提示

### 4. 创建自定义任务

继承 `Task` 基类，实现 `execute()` 方法：

```python
from core.task_scheduler import Task

class MyCustomTask(Task):
    def execute(self):
        # 实现你的任务逻辑
        pass
```

### 4. 打包为可执行文件

```bash
pyinstaller xianyu_boot.spec
```

## 功能特性

### 已实现 ✅
- ✅ 基于 Airtest 的图像识别和操作
- ✅ CustomTkinter 现代化 GUI 界面
- ✅ 多线程任务执行
- ✅ 任务调度和编排
- ✅ 配置管理
- ✅ 日志记录
- ✅ 异常处理
- ✅ PyInstaller 打包支持
- ✅ **ADB 设备连接**（支持夜神模拟器）
- ✅ **自动启动咸鱼之王 APP**
- ✅ 动态端口配置（支持自定义模拟器端口）
- ✅ ADB 工具链自动查找（project-tools/系统/夜神）

### 规划中 📋
- ⏳ 具体的游戏任务自动化脚本
- ⏳ 更多的图像识别逻辑
- ⏳ 定时任务功能
- ⏳ 脚本录制和回放

## 后续开发

你可以在此基础上添加：
- 具体的游戏任务实现
- 更多的图像识别逻辑
- ADB 命令封装
- 模拟器自动连接
- 定时任务功能
- 脚本录制和回放

## 注意事项

1. 确保已安装 ADB 并配置好环境变量
2. USB 调试需要在模拟器/设备上开启
3. 图像识别需要提供清晰的截图模板
4. 建议在测试环境充分测试后再部署
