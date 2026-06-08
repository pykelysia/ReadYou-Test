"""
ReadYou — uiautomator2 功能测试

覆盖核心用户流程：
  1. 启动页 → 同意协议 → 进入主界面
  2. 主界面元素验证
  3. 筛选栏切换
  4. 导航到设置页
  5. 从设置页返回
"""

import pytest
import uiautomator2 as u2

PACKAGE_NAME = "me.ash.reader"
LAUNCH_TIMEOUT = 5
UI_TIMEOUT = 3


@pytest.fixture(scope="session")
def d(request):
    """初始化设备连接。"""
    serial = request.config.getoption("--serial", default=None)
    addr = request.config.getoption("--addr", default=None)

    if addr:
        device = u2.connect(addr)
    elif serial:
        device = u2.connect(serial)
    else:
        device = u2.connect()

    device.implicitly_wait(UI_TIMEOUT)
    yield device
    device.app_stop(PACKAGE_NAME)


def pytest_addoption(parser):
    parser.addoption("--serial", action="store", help="Device serial number")
    parser.addoption("--addr", action="store", help="Device WiFi address")


@pytest.fixture(autouse=True)
def reset_app(d):
    """确保测试前应用处于初始状态。"""
    d.app_stop(PACKAGE_NAME)
    d.app_clear(PACKAGE_NAME)
    d.app_start(PACKAGE_NAME, wait=True)
    d.wait_timeout(LAUNCH_TIMEOUT)
    yield


# ── 启动页 ─────────────────────────────────────────────────


class TestStartupPage:
    """启动页测试——用户在首次启动时看到的欢迎和协议页面。"""

    def test_startup_and_agree(self, d):
        """验证启动页显示欢迎文本和同意按钮，点击后进入主界面。"""
        assert d(text="Welcome").exists, "启动页应显示 Welcome 标题"
        assert d(text="Agree").exists, "启动页应显示 Agree 按钮"

        d(text="Agree").click()
        d(text="Feeds").wait(timeout=UI_TIMEOUT)
        assert d(text="Feeds").exists, "同意后应进入主界面，显示 Feeds 标题"


# ── 主界面 ─────────────────────────────────────────────────


class TestFeedsPage:
    """主界面（FeedsPage）元素验证。"""

    @pytest.fixture(autouse=True)
    def skip_startup(self, d):
        """跳过启动页，进入主界面。"""
        if d(text="Welcome").exists:
            d(text="Agree").click()
            d(text="Feeds").wait(timeout=UI_TIMEOUT)

    def test_feeds_page_elements(self, d):
        """验证主界面关键元素是否存在。"""
        assert d(text="Feeds").exists, "主界面应显示 Feeds 标题"
        assert d(text="All").exists, "应显示 All 筛选按钮"
        assert d(text="Unread").exists, "应显示 Unread 筛选按钮"
        assert d(text="Starred").exists, "应显示 Starred 筛选按钮"
        assert d(text="Feeds").exists, "应显示 Feeds 标签"

    def test_filter_switching(self, d):
        """验证筛选栏切换功能。"""
        filters = ["All", "Unread", "Starred"]
        for f in filters:
            tab = d(text=f)
            tab.click()
            assert tab.exists, f"点击 {f} 筛选按钮后应保持显示"


# ── 设置 ────────────────────────────────────────────────────


class TestSettingsNavigation:
    """设置页导航测试。"""

    @pytest.fixture(autouse=True)
    def skip_startup(self, d):
        if d(text="Welcome").exists:
            d(text="Agree").click()
            d(text="Feeds").wait(timeout=UI_TIMEOUT)

    def test_navigate_to_settings(self, d):
        """从主界面进入设置页，验证关键元素。"""
        d(text="Settings").click()
        d(text="Accounts").wait(timeout=UI_TIMEOUT)

        assert d(text="Accounts").exists, "设置页应显示 Accounts 选项"
        assert d(text="Color & style").exists, "设置页应显示 Color & style 选项"
        assert d(text="Interaction").exists, "设置页应显示 Interaction 选项"
        assert d(text="Languages").exists, "设置页应显示 Languages 选项"
        assert d(text="Troubleshooting").exists, "设置页应显示 Troubleshooting 选项"
        assert d(text="Tips & support").exists, "设置页应显示 Tips & support 选项"

    def test_navigate_back_from_settings(self, d):
        """从设置页返回主界面，验证主界面元素恢复。"""
        d(text="Settings").click()
        d(text="Accounts").wait(timeout=UI_TIMEOUT)

        d(description="Back").click()
        d(text="Feeds").wait(timeout=UI_TIMEOUT)
        assert d(text="Feeds").exists, "返回后应显示主界面 Feeds 标题"
        assert d(text="All").exists, "返回后筛选栏应正常显示"


# ── 流程测试 ────────────────────────────────────────────────


class TestUserFlow:
    """完整用户流程——打开应用、浏览、进入设置、返回。"""

    def test_complete_user_flow(self, d):
        """
        模拟用户操作流程：
        1. 同意协议 → 2. 切换筛选 → 3. 进入设置 → 4. 返回主页
        """
        # 1. 同意协议
        if d(text="Welcome").exists:
            d(text="Agree").click()
        d(text="Feeds").wait(timeout=UI_TIMEOUT)

        # 2. 依次切换不同筛选
        for filter_name in ["Unread", "Starred", "All"]:
            d(text=filter_name).click()
            assert d(text=filter_name).exists

        # 3. 进入设置页
        d(text="Settings").click()
        d(text="Accounts").wait(timeout=UI_TIMEOUT)
        assert d(text="Color & style").exists

        # 4. 返回主页
        d(description="Back").click()
        d(text="Feeds").wait(timeout=UI_TIMEOUT)
        assert d(text="Feeds").exists
        assert d(text="All").exists
