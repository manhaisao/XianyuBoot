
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
    
    @handle_exception(default_return=False)
    def execute(self):
        """执行登录任务"""
        try:
            logger.info("开始执行登录任务")
            
            # 检查设备连接
            if not self.device_manager.is_connected:
                raise Exception("设备未连接")
            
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
                
                # 关闭可能出现的广告弹窗
                logger.info("检查并关闭广告弹窗...")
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
    def _close_ad_popup(self) -> bool:
        """
        关闭广告弹窗
        策略：多次检测，确保广告完全加载后再关闭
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
            
            # 第一阶段：等待广告加载或确认主页已显示
            logger.info("[阶段 1] 等待界面稳定...")
            initial_wait = 5  # 初始等待时间，让广告有机会加载
            sleep(initial_wait)
            
            # 检查是否已经是主页（没有广告）
            home_displayed = False
            ad_displayed = False
            
            if os.path.exists(self.home_image):
                home_displayed = self.image_operator.is_image_displayed(self.home_image, threshold=0.7)
                logger.info(f"初始检测 - 主页元素：{'✓ 已显示' if home_displayed else '✗ 未显示'}")
            
            if os.path.exists(self.home_ad_image):
                ad_displayed = self.image_operator.is_image_displayed(self.home_ad_image, threshold=0.7)
                logger.info(f"初始检测 - 广告弹窗：{'✓ 已显示' if ad_displayed else '✗ 未显示'}")
            
            # 如果一开始就显示了主页且没有广告，说明不需要关闭
            if home_displayed and not ad_displayed:
                logger.info("初始状态已是主页，无需关闭广告")
                # 但仍需等待几秒确认没有延迟出现的广告
                logger.info("等待 3 秒确认无延迟广告...")
                sleep(3)
                
                # 再次检查
                if os.path.exists(self.home_ad_image):
                    ad_displayed = self.image_operator.is_image_displayed(self.home_ad_image, threshold=0.7)
                    if ad_displayed:
                        logger.info("检测到延迟出现的广告，开始关闭流程")
                    else:
                        logger.info("确认无广告，完成")
                        return True
            
            # 第二阶段：关闭广告弹窗
            logger.info("[阶段 2] 开始关闭广告弹窗...")
            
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
                    logger.info(f"当前检测 - 广告弹窗：{'✓ 存在' if current_ad_detected else '✗ 不存在'}")
                
                # 检测主页
                current_home_detected = False
                if os.path.exists(self.home_image):
                    current_home_detected = self.image_operator.is_image_displayed(self.home_image, threshold=0.7)
                    logger.info(f"当前检测 - 主页元素：{'✓ 已显示' if current_home_detected else '✗ 未显示'}")
                
                # ✅ 判断逻辑：只有当主页显示且广告不存在时才认为成功
                if current_home_detected and not current_ad_detected:
                    logger.info("✓ 主页已显示且广告已关闭")
                    # 再等待一下确认没有后续广告
                    sleep(0.5)
                    
                    # 最终确认（二次检测，避免误判）
                    final_check_ad = False
                    if os.path.exists(self.home_ad_image):
                        # 第二次检测，使用相同的阈值
                        final_check_ad = self.image_operator.is_image_displayed(self.home_ad_image, threshold=0.7)
                        logger.info(f"最终确认 - 广告弹窗：{'⚠ 仍存在' if final_check_ad else '✓ 不存在'}")
                    
                    if not final_check_ad:
                        logger.info("最终确认：广告弹窗已完全关闭")
                        logger.info("[阶段 3] 提前完成 - 广告已成功关闭")
                        return True  # ✅ 直接返回，不再继续点击
                    else:
                        logger.warning("⚠️ 检测到新广告，继续关闭流程")
                        # 发现了新广告，需要继续循环，所以跳过本次点击
                        sleep(1)
                        continue  # ✅ 跳过点击，直接进入下一次检测
                
                # ❗ 只有当广告存在或主页未显示时，才执行点击操作
                
                # 点击屏幕空白区域关闭弹窗（左下角）
                # 通常空白区域在屏幕的左下角或右下角
                click_x = width * 0.2  # 左侧 20% 位置
                click_y = height * 0.85  # 底部 85% 位置（更靠下）
                
                logger.info(f"点击位置：({click_x}, {click_y})")
                success = self.image_operator.click_position(click_x, click_y)
                
                if not success:
                    logger.warning("首次点击失败，尝试右下角")
                    # 如果点击失败，尝试右下角
                    click_x = width * 0.8
                    click_y = height * 0.85
                    logger.info(f"尝试点击右下角：({click_x}, {click_y})")
                    self.image_operator.click_position(click_x, click_y)
                
                # 等待一下让界面响应
                sleep(1.5)  # 增加等待时间，让动画完成
            
            # 第三阶段：最终确认
            logger.info("[阶段 3] 最终确认...")
            logger.info(f"已尝试 {max_attempts} 次点击")
            
            # 最终检查主页和广告状态
            final_home = False
            final_ad = False
            
            if os.path.exists(self.home_image):
                final_home = self.image_operator.is_image_displayed(self.home_image, threshold=0.7)
            if os.path.exists(self.home_ad_image):
                final_ad = self.image_operator.is_image_displayed(self.home_ad_image, threshold=0.7)
            
            logger.info(f"最终状态 - 主页：{'✓' if final_home else '✗'}, 广告：{'✗' if not final_ad else '⚠ 仍存在'}")
            
            if final_home and not final_ad:
                logger.info("✓ 成功关闭广告弹窗")
                return True
            elif final_home:
                logger.warning("⚠ 主页已显示但可能有残留广告，继续执行")
                return True  # 只要主页显示了就继续
            else:
                logger.error("✗ 未能确认主页状态")
                return True  # 即使未检测到主页，也返回 True 继续执行
            
        except Exception as e:
            logger.error(f"关闭广告弹窗失败：{e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
