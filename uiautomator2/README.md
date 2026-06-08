# ReadYou uiautomator2 功能测试

## 环境准备

```bash
pip install -r requirements.txt
```

## 连接设备

确保 Android 设备已通过 USB 连接并开启开发者选项：

```bash
# 初始化 uiautomator2
python -m uiautomator2 init
```

## 运行测试

```bash
# 运行所有测试（默认使用 USB 连接）
pytest test_readyou.py

# 指定设备序列号
pytest test_readyou.py --serial <device_serial>

# 指定 WiFi 地址
pytest test_readyou.py --addr <device_ip>

# 运行特定测试
pytest test_readyou.py::test_startup_and_agree -v

# 生成详细报告
pytest test_readyou.py -v --tb=long
```

## 测试内容

| 测试 | 覆盖场景 |
|------|---------|
| test_startup_and_agree | 启动页 → 同意协议 → 进入主界面 |
| test_feeds_page_elements | 主界面元素验证（标题、筛选栏、设置按钮） |
| test_navigate_to_settings | 从主界面进入设置页 |
| test_filter_switching | 筛选栏切换 All / Unread / Starred |
| test_settings_page_elements | 设置页元素验证 |
| test_navigate_back_from_settings | 从设置页返回主界面 |

## 注意事项

- 设备上需已安装 ReadYou 应用
- 首次运行会先安装 `uiautomator2` 服务到设备
- 测试使用 `me.ash.reader` 包名
