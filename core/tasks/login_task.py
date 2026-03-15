
from core.task_scheduler import Task
from utils.logger import logger
from utils.exception_handler import handle_exception, retry_on_exception
import os


class LoginTask(Task):
    """登录任务 - 自动点击登录按钮"""
    
    def __init__(self, device_manager, image_operator):
        super().__init__("login", "自动登录游戏")
        self.device_manager = device_manager
        self.image_operator = image_operator
        self.login_button_image = "images/login_button.png"
        self.home_ad_image = "images/home_ad.png"  # 广告弹窗
        self.home_image = "images/home.png"  # 主页标志
        self.guaji_image = "images/guaji.png"  # 挂机标志
    
    @handle_exception(default_return=False)
    def execute(self):
        """执行登录任务"""
        try:
            logger.info("开始执行登录任务")
            
            # 检查设备连接
            if not self.device_manager.is_connected:
                raise Exception("设备未连接")
            
            # 1. 首先检查是否已经在首页或挂机页面
            logger.info("检查是否已在首页或挂机页面...")
            if self._is_already_in_home_or_guaji():
                logger.info("✓ 应用已在首页或挂机页面，无需重复登录")
                # 直接启动广告监听线程
                logger.info("启动广告监听线程...")
                self._start_ad_monitor()
                logger.info("广告监听线程已启动，将在后台持续检测并关闭广告")
                return True
            
            logger.info("⚠ 未在首页或挂机页面，开始执行登录流程...")
            
            # 等待一段时间让游戏加载完成
            from airtest.core.api import sleep
            sleep(3)
            logger.info("等待游戏加载...")
            
            # 方法 1: 通过图像识别查找并点击登录按钮
            login_success = self._click_login_button()
            
            if not login_success:
                # 方法 2: 如果图像识别失败，尝试通过坐标点击
                logger.warning("图像识别失败，尝试备用方案（坐标点击）")
                login_success = self._try_alternative_login()
            
            if login_success:
                logger.info("登录操作完成")
                # 等待登录动画和加载
                sleep(2)
                
                # 确认进入主页并启动广告监听线程
                logger.info("开始验证是否进入主页...")
                home_verified = self._verify_home_page()
                
                if home_verified:
                    logger.info("✓ 已成功进入主页")
                    # 启动广告监听线程
                    logger.info("启动广告监听线程...")
                    self._start_ad_monitor()
                    logger.info("广告监听线程已启动，将在后台持续检测并关闭广告")
                else:
                    logger.warning("⚠ 未能验证主页状态，但仍会尝试关闭可能存在的广告")
                    self._close_ad_popup()
                
                return True
            else:
                logger.error("登录失败")
                return False
                
        except Exception as e:
            logger.error(f"登录任务执行异常：{e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    @handle_exception(default_return=False)
    def _click_login_button(self) -> bool:
        """
        方法 1: 通过图像识别点击登录按钮
        :return: 是否成功点击
        """
        try:
            # 检查登录按钮图像是否存在
            if os.path.exists(self.login_button_image):
                logger.info(f"方法 1: 图像识别 - 查找登录按钮：{self.login_button_image}")
                
                # 使用图像识别点击
                success = self.image_operator.click_image(
                    self.login_button_image, 
                    timeout=10,
                    threshold=0.7
                )
                
                if success:
                    logger.info("成功点击登录按钮（图像识别）")
                    return True
                else:
                    logger.warning("图像识别未找到登录按钮")
            else:
                logger.warning(f"登录按钮图像文件不存在：{self.login_button_image}")
            
            return False
            
        except Exception as e:
            logger.error(f"图像识别点击登录按钮失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    @handle_exception(default_return=False)
    def _is_already_in_home_or_guaji(self) -> bool:
        """
        检查是否已经在首页或挂机页面
        :return: 是否已在首页或挂机页面
        """
        try:
            from airtest.core.api import sleep
            
            logger.info("检测首页和挂机页面...")
            
            # 检查 home.png
            home_displayed = False
            if os.path.exists(self.home_image):
                home_displayed = self.image_operator.is_image_displayed(self.home_image, threshold=0.7)
                logger.info(f"首页检测 (home.png): {'✓ 已显示' if home_displayed else '✗ 未显示'}")
            else:
                logger.warning(f"首页图像文件不存在：{self.home_image}")
            
            # 如果首页检测到，直接返回成功
            if home_displayed:
                logger.info("✓ 检测到首页，应用已在运行中")
                return True
            
            # 检查 guaji.png
            guaji_displayed = False
            if os.path.exists(self.guaji_image):
                guaji_displayed = self.image_operator.is_image_displayed(self.guaji_image, threshold=0.7)
                logger.info(f"挂机页面检测 (guaji.png): {'✓ 已显示' if guaji_displayed else '✗ 未显示'}")
            else:
                logger.warning(f"挂机页面图像文件不存在：{self.guaji_image}")
            
            # 如果挂机页面检测到，返回成功
            if guaji_displayed:
                logger.info("✓ 检测到挂机页面，应用已在运行中")
                return True
            
            # 等待 2 秒后再次检测（防止界面正在切换中）
            logger.info("等待 2 秒后再次检测...")
            sleep(2)
            
            # 第二次检测
            if os.path.exists(self.home_image):
                home_displayed = self.image_operator.is_image_displayed(self.home_image, threshold=0.7)
                if home_displayed:
                    logger.info("✓ 二次检测：检测到首页")
                    return True
            
            if os.path.exists(self.guaji_image):
                guaji_displayed = self.image_operator.is_image_displayed(self.guaji_image, threshold=0.7)
                if guaji_displayed:
                    logger.info("✓ 二次检测：检测到挂机页面")
                    return True
            
            logger.info("✗ 未检测到首页或挂机页面")
            return False
            
        except Exception as e:
            logger.error(f"检测首页或挂机页面失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    @handle_exception(default_return=False)
    def _try_alternative_login(self) -> bool:
        """
        方法 2: 备用登录方案 - 通过坐标点击
        （当图像识别失败时使用）
        :return: 是否成功
        """
        try:
            resolution = self.device_manager.get_resolution()
            if not resolution:
                logger.error("无法获取设备分辨率")
                return False
            
            width, height = resolution
            logger.info(f"方法 2: 坐标点击 - 设备分辨率：{width}x{height}")
            
            # 计算登录按钮的大致位置（常见位置）
            # 通常在屏幕下方中间位置
            click_x = width * 0.5  # 水平居中
            click_y = height * 0.62  # 垂直 60% 位置
            
            logger.info(f"尝试点击坐标：({click_x}, {click_y})")
            
            # 点击
            success = self.image_operator.click_position(click_x, click_y)

            if success:
                logger.info("成功点击登录按钮（坐标方式）")
                return True
            else:
                logger.warning("坐标点击失败")
            
            return False
            
        except Exception as e:
            logger.error(f"备用登录方案（坐标点击）失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    @handle_exception(default_return=False)
    def _verify_home_page(self, timeout=10) -> bool:
        """
        验证是否进入主页
        :param timeout: 验证超时时间（秒）
        :return: 是否验证成功
        """
        try:
            from airtest.core.api import sleep
            import time
                
            logger.info("开始验证主页...")
                
            if not os.path.exists(self.home_image):
                logger.warning(f"主页图像文件不存在：{self.home_image}")
                return False
                
            start_time = time.time()
            check_interval = 1  # 每 1 秒检测一次
                
            while time.time() - start_time < timeout:
                elapsed = int(time.time() - start_time)
                logger.info(f"主页验证中... ({elapsed}/{timeout}秒)")
                    
                # 检测主页元素
                home_displayed = self.image_operator.is_image_displayed(self.home_image, threshold=0.7)
                    
                if home_displayed:
                    logger.info("✓ 检测到主页元素，验证成功")
                    return True
                else:
                    logger.debug(f"第 {elapsed} 秒未检测到主页元素")
                    
                sleep(check_interval)
                
            logger.warning(f"⚠ {timeout}秒内未检测到主页元素")
            return False
                
        except Exception as e:
            logger.error(f"验证主页失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
        
    def _start_ad_monitor(self):
        """
        启动广告监听线程
        在后台持续检测广告弹窗并自动关闭
        """
        try:
            import threading
                
            # 创建并启动守护线程
            monitor_thread = threading.Thread(
                target=self._ad_monitor_loop,
                name="AdMonitor",
                daemon=True
            )
                
            monitor_thread.start()
            logger.info("广告监听线程已启动")
                
        except Exception as e:
            logger.error(f"启动广告监听线程失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
    
    def _start_background_ad_checker(self, check_interval=30):
        """
        启动后台广告检测任务
        每隔指定时间检测广告，如果发现就点击关闭（只执行一次）
        :param check_interval: 检测间隔（秒），默认 30 秒
        """
        try:
            import threading
            
            logger.info(f"启动后台广告检测任务，检测间隔：{check_interval}秒")
            
            # 创建并启动守护线程
            checker_thread = threading.Thread(
                target=self._background_ad_check_loop,
                args=(check_interval,),
                name="BackgroundAdChecker",
                daemon=True
            )
            
            checker_thread.start()
            logger.info("后台广告检测任务已启动")
                
        except Exception as e:
            logger.error(f"启动后台广告检测任务失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
    
    def _background_ad_check_loop(self, check_interval=30):
        """
        后台广告检测循环（在线程中运行）
        每隔指定时间检测广告，发现广告就点击关闭（只执行一次，不循环判断）
        :param check_interval: 检测间隔（秒）
        """
        try:
            from airtest.core.api import sleep
            import time
            
            logger.info(f"[后台广告检测] 任务启动，检测间隔：{check_interval}秒")
            
            resolution = self.device_manager.get_resolution()
            if not resolution:
                logger.error("[后台广告检测] 无法获取设备分辨率，任务退出")
                return
            
            width, height = resolution
            
            # 持续运行，直到程序结束
            while True:
                try:
                    # 等待检测间隔
                    sleep(check_interval)
                    
                    logger.info(f"[后台广告检测] 开始检测广告...")
                    
                    # 检测广告是否存在
                    ad_detected = False
                    if os.path.exists(self.home_ad_image):
                        ad_detected = self.image_operator.is_image_displayed(self.home_ad_image, threshold=0.7)
                        logger.info(f"[后台广告检测] 检测结果：{'⚠ 发现广告' if ad_detected else '✓ 无广告'}")
                    
                    if ad_detected:
                        logger.info("[后台广告检测] 发现广告弹窗，执行关闭操作...")
                        
                        # 尝试关闭广告（只执行一次，不循环判断是否成功）
                        click_x = width * 0.2
                        click_y = height * 0.85
                        
                        logger.info(f"[后台广告检测] 点击位置：({click_x}, {click_y})")
                        success = self.image_operator.click_position(click_x, click_y)
                        
                        if not success:
                            logger.warning("[后台广告检测] 首次点击失败，尝试右下角")
                            click_x = width * 0.8
                            click_y = height * 0.85
                            logger.info(f"[后台广告检测] 尝试点击右下角：({click_x}, {click_y})")
                            self.image_operator.click_position(click_x, click_y)
                        
                        logger.info("[后台广告检测] 已执行关闭操作，继续下一轮检测...")
                    else:
                        logger.debug("[后台广告检测] 未发现广告，继续下一轮检测...")
                        
                except Exception as e:
                    logger.error(f"[后台广告检测] 单次检测异常：{e}")
                    import traceback
                    logger.error(traceback.format_exc())
                    # 即使单次检测失败，也继续下一轮
                    continue
            
        except Exception as e:
            logger.error(f"[后台广告检测] 任务异常：{e}")
            import traceback
            logger.error(traceback.format_exc())
        
    def _ad_monitor_loop(self):
        """
        广告监听循环（在线程中运行）
        持续检测广告弹窗并关闭
        """
        try:
            from airtest.core.api import sleep
            import time
                
            logger.info("[广告监听线程] 启动成功")
            logger.info("[广告监听线程] 开始持续检测广告弹窗...")
                
            resolution = self.device_manager.get_resolution()
            if not resolution:
                logger.error("[广告监听线程] 无法获取设备分辨率，线程退出")
                return
                
            width, height = resolution
            monitor_duration = 15  # 监听持续时间（秒），可根据需要调整
            check_interval = 2  # 检测间隔（秒）
            max_close_attempts = 3  # 单个广告最大关闭尝试次数
                
            start_time = time.time()
            close_attempts = 0
            last_ad_check_time = start_time
                
            while time.time() - start_time < monitor_duration:
                elapsed = int(time.time() - start_time)
                current_time = time.time()
                    
                # 定期输出状态日志（每 10 秒）
                if int(elapsed) % 10 == 0 and int(current_time - last_ad_check_time) >= 10:
                    logger.info(f"[广告监听线程] 运行中... 已运行 {elapsed}/{monitor_duration}秒")
                    last_ad_check_time = current_time
                    
                # 检测广告是否存在
                ad_detected = False
                if os.path.exists(self.home_ad_image):
                    ad_detected = self.image_operator.is_image_displayed(self.home_ad_image, threshold=0.7)
                    logger.info(f"[广告监听线程] 检测：{'⚠ 发现广告' if ad_detected else '✓ 无广告'}")
                    
                if ad_detected:
                    logger.info("[广告监听线程] 发现广告弹窗，开始关闭...")
                        
                    # 尝试关闭广告
                    click_x = width * 0.2
                    click_y = height * 0.85
                        
                    logger.info(f"[广告监听线程] 点击位置：({click_x}, {click_y})")
                    success = self.image_operator.click_position(click_x, click_y)
                        
                    if not success:
                        logger.warning("[广告监听线程] 首次点击失败，尝试右下角")
                        click_x = width * 0.8
                        click_y = height * 0.85
                        logger.info(f"[广告监听线程] 尝试点击右下角：({click_x}, {click_y})")
                        self.image_operator.click_position(click_x, click_y)
                        
                    close_attempts += 1
                    logger.info(f"[广告监听线程] 已尝试关闭 {close_attempts}/{max_close_attempts} 次")
                        
                    # 等待界面响应
                    sleep(2)
                        
                    # 检查广告是否已关闭
                    ad_still_exists = False
                    if os.path.exists(self.home_ad_image):
                        ad_still_exists = self.image_operator.is_image_displayed(self.home_ad_image, threshold=0.7)
                        
                    if not ad_still_exists:
                        logger.info("[广告监听线程] ✓ 广告已成功关闭")
                        close_attempts = 0  # 重置计数器
                    elif close_attempts >= max_close_attempts:
                        logger.warning("[广告监听线程] ⚠ 已达到最大尝试次数，广告可能无法关闭")
                        close_attempts = 0  # 重置计数器，继续尝试下一个
                else:
                    # 没有广告，等待下次检测
                    sleep(check_interval)
                
            logger.info(f"[广告监听线程] 监听结束，共运行 {int(monitor_duration)} 秒")
            logger.info("[广告监听线程] 线程退出")
                
        except Exception as e:
            logger.error(f"[广告监听线程] 异常：{e}")
            import traceback
            logger.error(traceback.format_exc())
        
    @handle_exception(default_return=False)
    def _close_ad_popup(self) -> bool:
        """
        关闭广告弹窗（备用方案）
        当广告监听线程未启动或失效时使用
        :return: 是否成功关闭弹窗
        """
        try:
            from airtest.core.api import sleep
                
            resolution = self.device_manager.get_resolution()
            if not resolution:
                logger.error("无法获取设备分辨率")
                return False
                
            width, height = resolution
            logger.info(f"设备分辨率：{width}x{height}")
                
            # 最大尝试次数
            max_attempts = 5
            attempt = 0
                
            while attempt < max_attempts:
                attempt += 1
                logger.info(f"第 {attempt} 次尝试关闭广告弹窗...")
                    
                # 每次点击前都重新检测广告是否存在
                current_ad_detected = False
                if os.path.exists(self.home_ad_image):
                    current_ad_detected = self.image_operator.is_image_displayed(self.home_ad_image, threshold=0.7)
                    logger.info(f"当前检测 - 广告弹窗:{'✓ 存在' if current_ad_detected else '✗ 不存在'}")
                    
                # 检测主页
                current_home_detected = False
                if os.path.exists(self.home_image):
                    current_home_detected = self.image_operator.is_image_displayed(self.home_image, threshold=0.7)
                    logger.info(f"当前检测 - 主页元素:{'✓ 已显示' if current_home_detected else '✗ 未显示'}")
                    
                # ✅ 判断逻辑：只有当主页显示且广告不存在时才认为成功
                if current_home_detected and not current_ad_detected:
                    logger.info("✓ 主页已显示且广告已关闭")
                    sleep(0.5)
                        
                    # 最终确认
                    final_check_ad = False
                    if os.path.exists(self.home_ad_image):
                        final_check_ad = self.image_operator.is_image_displayed(self.home_ad_image, threshold=0.7)
                        logger.info(f"最终确认 - 广告弹窗:{'⚠ 仍存在' if final_check_ad else '✓ 不存在'}")
                        
                    if not final_check_ad:
                        logger.info("最终确认：广告弹窗已完全关闭")
                        return True
                    else:
                        logger.warning("⚠️ 检测到新广告，继续关闭流程")
                        sleep(1)
                        continue
                    
                # 点击屏幕空白区域关闭弹窗（左下角）
                click_x = width * 0.2
                click_y = height * 0.85
                    
                logger.info(f"点击位置：({click_x}, {click_y})")
                success = self.image_operator.click_position(click_x, click_y)
                    
                if not success:
                    logger.warning("首次点击失败，尝试右下角")
                    click_x = width * 0.8
                    click_y = height * 0.85
                    logger.info(f"尝试点击右下角：({click_x}, {click_y})")
                    self.image_operator.click_position(click_x, click_y)
                    
                sleep(1.5)
                
            # 最终确认
            logger.info("最终确认...")
            logger.info(f"已尝试 {max_attempts} 次点击")
                
            final_home = False
            final_ad = False
                
            if os.path.exists(self.home_image):
                final_home = self.image_operator.is_image_displayed(self.home_image, threshold=0.7)
            if os.path.exists(self.home_ad_image):
                final_ad = self.image_operator.is_image_displayed(self.home_ad_image, threshold=0.7)
                
            logger.info(f"最终状态 - 主页:{'✓' if final_home else '✗'}, 广告:{'✗' if not final_ad else '⚠ 仍存在'}")
                
            if final_home and not final_ad:
                logger.info("✓ 成功关闭广告弹窗")
                return True
            elif final_home:
                logger.warning("⚠ 主页已显示但可能有残留广告，继续执行")
                return True
            else:
                logger.error("✗ 未能确认主页状态")
                return True
                
        except Exception as e:
            logger.error(f"关闭广告弹窗失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
