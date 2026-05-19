#!/usr/bin/env python3
"""
智能健身系统数据库导出脚本
导出SQLite数据库为SQL脚本文件
"""

import sqlite3
import os
from datetime import datetime

def export_database_to_sql(db_path, output_path):
    """
    导出SQLite数据库到SQL文件
    
    Args:
        db_path: SQLite数据库文件路径
        output_path: 输出的SQL文件路径
    """
    try:
        # 连接数据库
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 打开输出文件
        with open(output_path, 'w', encoding='utf-8') as f:
            # 写入文件头
            f.write(f"""-- =====================================================
-- 智能健身辅助系统数据库导出脚本
-- 导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
-- 数据库文件: {os.path.basename(db_path)}
-- =====================================================

""")
            
            # 获取所有表名
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
            tables = cursor.fetchall()
            
            print(f"发现 {len(tables)} 个数据表")
            
            for table_info in tables:
                table_name = table_info[0]
                print(f"正在导出表: {table_name}")
                
                # 获取表结构
                cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table_name}'")
                create_sql = cursor.fetchone()[0]
                
                # 写入建表语句
                f.write(f"\n-- ----------------------------\n")
                f.write(f"-- Table structure for {table_name}\n")
                f.write(f"-- ----------------------------\n")
                f.write(f"DROP TABLE IF EXISTS `{table_name}`;\n")
                f.write(f"{create_sql};\n\n")
                
                # 获取表数据
                cursor.execute(f"SELECT * FROM `{table_name}`")
                rows = cursor.fetchall()
                
                if rows:
                    # 获取列信息
                    cursor.execute(f"PRAGMA table_info(`{table_name}`)")
                    columns_info = cursor.fetchall()
                    column_names = [col[1] for col in columns_info]
                    
                    # 写入数据插入语句
                    f.write(f"-- ----------------------------\n")
                    f.write(f"-- Records of {table_name}\n")
                    f.write(f"-- ----------------------------\n")
                    
                    for row in rows:
                        # 转义数据中的特殊字符
                        escaped_values = []
                        for value in row:
                            if value is None:
                                escaped_values.append('NULL')
                            elif isinstance(value, str):
                                # 转义单引号
                                escaped_value = value.replace("'", "''")
                                escaped_values.append(f"'{escaped_value}'")
                            else:
                                escaped_values.append(str(value))
                        
                        columns_str = '`, `'.join(column_names)
                        values_str = ', '.join(escaped_values)
                        f.write(f"INSERT INTO `{table_name}` (`{columns_str}`) VALUES ({values_str});\n")
                else:
                    f.write(f"-- Table {table_name} is empty\n")
                
                f.write("\n")
            
            # 导出索引
            cursor.execute("SELECT name, sql FROM sqlite_master WHERE type='index' AND sql IS NOT NULL ORDER BY name")
            indexes = cursor.fetchall()
            
            if indexes:
                f.write("-- ============================\n")
                f.write("-- 索引定义\n")
                f.write("-- ============================\n\n")
                
                for index_info in indexes:
                    index_name, index_sql = index_info
                    if not index_sql.startswith('CREATE AUTOINCREMENT'):
                        f.write(f"{index_sql};\n")
            
        # 关闭连接
        conn.close()
        
        print(f"数据库导出完成！")
        print(f"输出文件: {output_path}")
        return True
        
    except Exception as e:
        print(f"导出数据库时发生错误: {str(e)}")
        return False


def main():
    """主函数"""
    # 数据库路径配置
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_dir)
    
    db_path = os.path.join(project_root, 'web-flask', 'database', 'fitness.db')
    output_dir = os.path.join(project_root, 'source')
    
    # 确保输出目录存在
    os.makedirs(output_dir, exist_ok=True)
    
    # 生成输出文件名
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = f'smart_fitness_database_{timestamp}.sql'
    output_path = os.path.join(output_dir, output_file)
    
    print("=" * 60)
    print("智能健身辅助系统 - 数据库导出工具")
    print("=" * 60)
    print(f"数据库路径: {db_path}")
    print(f"输出路径: {output_path}")
    print("-" * 60)
    
    # 检查数据库文件是否存在
    if not os.path.exists(db_path):
        print(f"错误: 数据库文件不存在: {db_path}")
        return
    
    # 获取数据库文件大小
    db_size = os.path.getsize(db_path)
    print(f"数据库大小: {db_size / 1024:.2f} KB")
    
    # 执行导出
    success = export_database_to_sql(db_path, output_path)
    
    if success:
        # 获取输出文件大小
        output_size = os.path.getsize(output_path)
        print("=" * 60)
        print("✅ 数据库导出成功！")
        print(f"📁 文件位置: {output_path}")
        print(f"📊 文件大小: {output_size / 1024:.2f} KB")
        print("🎉 可以使用此SQL文件重新创建数据库结构并导入数据")
        print("=" * 60)
    else:
        print("❌ 数据库导出失败！")


if __name__ == "__main__":
    main()