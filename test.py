#!/usr/bin/env python3
"""
测试StandaloneJavaParser的功能
"""

import os
import tempfile
from standalone_parser import StandaloneJavaParser


def create_test_java_files():
    """创建测试用的Java文件"""
    test_dir = tempfile.mkdtemp()
    
    # 创建一个简单的Controller
    controller_code = '''
package com.example.controller;

import org.springframework.web.bind.annotation.*;
import org.springframework.stereotype.Controller;

@RestController
@RequestMapping("/api/users")
public class UserController {
    
    @GetMapping
    public String getAllUsers() {
        return "get all users";
    }
    
    @GetMapping("/{id}")
    public String getUserById(@PathVariable Long id) {
        return "get user by id";
    }
    
    @PostMapping
    public String createUser(@RequestBody String user) {
        return "create user";
    }
    
    @PutMapping("/{id}")
    public String updateUser(@PathVariable Long id, @RequestBody String user) {
        return "update user";
    }
    
    @DeleteMapping("/{id}")
    public String deleteUser(@PathVariable Long id) {
        return "delete user";
    }
}
'''
    
    # 创建另一个Controller
    order_controller_code = '''
package com.example.controller;

import org.springframework.web.bind.annotation.*;

@Controller
@RequestMapping("/api/orders")
public class OrderController {
    
    @GetMapping
    public String getAllOrders() {
        return "get all orders";
    }
    
    @PostMapping
    public String createOrder() {
        return "create order";
    }
}
'''
    
    # 创建一个非Controller类（应该被忽略）
    service_code = '''
package com.example.service;

import org.springframework.stereotype.Service;

@Service
public class UserService {
    
    public String getUser() {
        return "user service";
    }
}
'''
    
    # 写入文件
    controller_dir = os.path.join(test_dir, 'src', 'main', 'java', 'com', 'example', 'controller')
    service_dir = os.path.join(test_dir, 'src', 'main', 'java', 'com', 'example', 'service')
    
    os.makedirs(controller_dir, exist_ok=True)
    os.makedirs(service_dir, exist_ok=True)
    
    with open(os.path.join(controller_dir, 'UserController.java'), 'w') as f:
        f.write(controller_code)
    
    with open(os.path.join(controller_dir, 'OrderController.java'), 'w') as f:
        f.write(order_controller_code)
    
    with open(os.path.join(service_dir, 'UserService.java'), 'w') as f:
        f.write(service_code)
    
    return test_dir


def test_standalone_parser():
    """测试StandaloneJavaParser"""
    print("创建测试文件...")
    test_dir = create_test_java_files()
    print(f"测试目录: {test_dir}")
    
    try:
        print("\n开始解析...")
        parser = StandaloneJavaParser(test_dir)
        controllers = parser.parse()
        
        print(f"\n找到 {len(controllers)} 个Controller")
        
        for controller in controllers:
            print(f"\nController: {controller.class_name}")
            print(f"基础URL: {controller.base_url}")
            print(f"API数量: {len(controller.apis)}")
            
            for api in controller.apis:
                print(f"  {api.method:6} {api.url:20} -> {api.method_name}")
        
        print("\n=== JSON格式输出 ===")
        print(parser.to_json(indent=2))
        
        print("\n=== 保存测试文件 ===")
        parser.save_to_file("test_result")
        print("测试文件已保存: test_result.json")
        
    except Exception as e:
        print(f"测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # 清理测试文件
        import shutil
        shutil.rmtree(test_dir)
        print(f"\n测试目录已清理: {test_dir}")


if __name__ == "__main__":
    test_standalone_parser()