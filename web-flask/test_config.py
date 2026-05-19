"""
配置验证脚本
"""
import os
import sys

def test_config():
    """测试所有配置"""
    print("\n" + "="*70)
    print("  智能健身辅助系统 - 配置验证")
    print("="*70 + "\n")
    
    success_count = 0
    total_count = 0
    
    # 1. 测试配置文件
    total_count += 1
    try:
        import config
        print("[✓] 配置文件加载成功")
        success_count += 1
    except Exception as e:
        print(f"[✗] 配置文件加载失败: {e}")
    
    # 2. 测试数据库路径
    total_count += 1
    try:
        from config import DATABASE_PATH
        print(f"[✓] 数据库路径: {DATABASE_PATH}")
        if os.path.exists(DATABASE_PATH):
            size = os.path.getsize(DATABASE_PATH) / 1024
            print(f"    文件大小: {size:.2f} KB")
            success_count += 1
        else:
            print(f"[!] 数据库文件不存在，需要初始化")
    except Exception as e:
        print(f"[✗] 数据库配置错误: {e}")
    
    # 3. 测试YOLO模型
    total_count += 1
    try:
        from config import YOLO_MODEL_PATH
        print(f"[✓] YOLO模型路径: {YOLO_MODEL_PATH}")
        if os.path.exists(YOLO_MODEL_PATH):
            size = os.path.getsize(YOLO_MODEL_PATH) / (1024 * 1024)
            print(f"    文件大小: {size:.2f} MB")
            success_count += 1
        else:
            print(f"[✗] YOLO模型文件不存在")
    except Exception as e:
        print(f"[✗] YOLO模型配置错误: {e}")
    
    # 4. 测试API密钥
    total_count += 1
    try:
        from config import DASHSCOPE_API_KEY
        if DASHSCOPE_API_KEY and not DASHSCOPE_API_KEY.startswith('your-'):
            print(f"[✓] API密钥: {DASHSCOPE_API_KEY[:20]}...{DASHSCOPE_API_KEY[-10:]}")
            success_count += 1
        else:
            print(f"[✗] API密钥未配置")
    except Exception as e:
        print(f"[✗] API密钥配置错误: {e}")
    
    # 5. 测试依赖包
    packages = {
        'Flask': 'flask',
        'Flask-CORS': 'flask_cors',
        'PyJWT': 'jwt',
        'OpenCV': 'cv2',
        'NumPy': 'numpy',
        'Ultralytics': 'ultralytics',
        'DashScope': 'dashscope',
        'Pillow': 'PIL',
        'python-dotenv': 'dotenv'
    }
    
    print(f"\n依赖包检查:")
    for name, module in packages.items():
        total_count += 1
        try:
            __import__(module)
            print(f"  [✓] {name}")
            success_count += 1
        except ImportError:
            print(f"  [✗] {name} - 未安装")
    
    # 6. 测试数据库连接
    total_count += 1
    try:
        from utils.db import get_db
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) as count FROM user")
            user_count = cursor.fetchone()['count']
            print(f"\n[✓] 数据库连接成功，用户数: {user_count}")
            success_count += 1
    except Exception as e:
        print(f"\n[✗] 数据库连接失败: {e}")
    
    # 7. 测试YOLO加载
    total_count += 1
    try:
        from ultralytics import YOLO
        from config import YOLO_MODEL_PATH
        if os.path.exists(YOLO_MODEL_PATH):
            print(f"[✓] YOLO模型路径有效")
            success_count += 1
        else:
            print(f"[✗] YOLO模型未找到")
    except Exception as e:
        print(f"[✗] YOLO加载测试失败: {e}")
    
    # 输出总结
    print("\n" + "="*70)
    print(f"  测试完成: {success_count}/{total_count} 项通过")
    if success_count == total_count:
        print("  [✓] 所有配置正确，可以启动服务！")
    else:
        print(f"  [!] 有 {total_count - success_count} 项配置需要修复")
    print("="*70 + "\n")
    
    return success_count == total_count


if __name__ == '__main__':
    try:
        success = test_config()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n[错误] 测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
