"""
示例：如何使用StandaloneJavaParser
"""

from standalone_parser import StandaloneJavaParser

def example_usage():
    # 创建解析器实例
    parser = StandaloneJavaParser("/path/to/your/java/project")
    
    # 执行解析
    controllers = parser.parse()
    
    # 打印结果概要
    print(f"找到 {len(controllers)} 个Controller")
    
    # 遍历所有Controller
    for controller in controllers:
        print(f"\nController: {controller.class_name}")
        print(f"基础URL: {controller.base_url}")
        print(f"API数量: {len(controller.apis)}")
        
        # 遍历该Controller的所有API
        for api in controller.apis:
            print(f"  {api.method} {api.url} -> {api.method_name}")
    
    # 输出为JSON
    print("\n=== JSON格式 ===")
    print(parser.to_json())
    
    # 保存到文件
    parser.save_to_file("analysis_result")


if __name__ == "__main__":
    example_usage()