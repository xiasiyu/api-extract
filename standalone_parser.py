import os
import re
import json
from typing import List, Dict, Any
from dataclasses import dataclass, asdict

import javalang
from javalang.parser import JavaSyntaxError
from javalang.tree import *


@dataclass
class ApiInfo:
    """API信息数据类"""
    method: str
    url: str
    method_name: str


@dataclass
class ControllerInfo:
    """Controller信息数据类"""
    class_name: str
    base_url: str
    apis: List[ApiInfo]


class StandaloneJavaParser:
    """独立的Java Controller解析器"""
    
    # 资源类注解名称（只分析Controller）
    __resource_interface_annotation_name = {'RestController', 'Controller'}
    
    # 排除的文件
    __exclusive_file = {'OMSGatewayClient.java', 'WMSGatewayClient.java', 'GlobalExceptionHandlerTest.java'}
    
    def __init__(self, repo_path: str):
        self.repo_path = repo_path
        self.controllers: List[ControllerInfo] = []
        self._code_file_count = 0
    
    def parse(self) -> List[ControllerInfo]:
        """解析仓库中的所有Controller"""
        self.controllers = []
        
        for path, dirs, files in os.walk(self.repo_path):
            for file in files:
                file_abs_path = os.path.join(path, file)
                print(f'正在解析文件: {file_abs_path}')
                
                if file.endswith(".java") and file not in self.__exclusive_file:
                    self._code_file_count += 1
                    try:
                        with open(file_abs_path, 'r', encoding='utf-8') as code_file:
                            java_tree: CompilationUnit = javalang.parse.parse(code_file.read())
                            if not isinstance(java_tree, CompilationUnit):
                                print(f'无法解析文件: {file_abs_path}')
                                continue
                            
                            # 只处理Controller类
                            controller_info = self._parse_controller(java_tree)
                            if controller_info:
                                self.controllers.append(controller_info)
                                
                    except JavaSyntaxError as e:
                        print(f'解析Java文件失败: {file_abs_path}, 错误: {e}')
                        continue
                    except Exception as e:
                        print(f'处理文件时出错: {file_abs_path}, 错误: {e}')
                        continue
        
        return self.controllers
    
    def _parse_controller(self, java_tree: CompilationUnit) -> ControllerInfo:
        """解析单个Controller类"""
        for type_declaration in getattr(java_tree, 'types'):
            # 过滤掉非类或接口声明
            if not isinstance(type_declaration, (ClassDeclaration, InterfaceDeclaration)):
                continue
            
            # 只处理Controller类
            if not self._is_controller_class(type_declaration):
                continue
            
            print(f'找到Controller: {type_declaration.name}')
            
            # 解析类级别的URL前缀
            base_url = self._parse_class_base_url(type_declaration)
            
            # 解析所有API方法
            apis = self._parse_controller_apis(type_declaration, base_url)
            
            return ControllerInfo(
                class_name=type_declaration.name,
                base_url=base_url,
                apis=apis
            )
        
        return None
    
    def _is_controller_class(self, declaration: Declaration) -> bool:
        """判断是否是Controller类"""
        annotations = getattr(declaration, 'annotations', [])
        return any(
            getattr(annotation, 'name') in self.__resource_interface_annotation_name 
            for annotation in annotations
        )
    
    def _parse_class_base_url(self, type_declaration) -> str:
        """解析类级别的RequestMapping注解获取基础URL"""
        annotations = getattr(type_declaration, 'annotations', [])
        request_mapping_annotations = self._filter_request_mapping_annotation(annotations)
        
        if not request_mapping_annotations:
            return ""
        
        # 取第一个RequestMapping注解的值
        annotation = request_mapping_annotations[0]
        url = self._parse_url_from_annotation(annotation)
        return self._standardize_url(url) if url else ""
    
    def _parse_controller_apis(self, type_declaration, base_url: str) -> List[ApiInfo]:
        """解析Controller中的所有API方法"""
        apis = []
        
        for _, method_declaration in type_declaration.filter(MethodDeclaration):
            annotations = getattr(method_declaration, 'annotations', [])
            request_mapping_annotations = self._filter_request_mapping_annotation(annotations)
            
            if not request_mapping_annotations:
                continue
            
            method_name = method_declaration.name
            
            for annotation in request_mapping_annotations:
                http_method = self._parse_http_method(annotation)
                url = self._parse_url_from_annotation(annotation)
                
                # 构建完整URL
                full_url = self._build_full_url(base_url, url)
                
                apis.append(ApiInfo(
                    method=http_method,
                    url=full_url,
                    method_name=method_name
                ))
        
        return apis
    
    def _filter_request_mapping_annotation(self, annotations: List[Annotation]) -> List[Annotation]:
        """过滤RequestMapping相关的注解"""
        resource_annotation_name = {
            'PostMapping', 'GetMapping', 'PutMapping', 'PatchMapping',
            'DeleteMapping', 'RequestMapping'
        }
        return [
            annotation for annotation in annotations 
            if getattr(annotation, 'name') in resource_annotation_name
        ]
    
    def _parse_http_method(self, annotation: Annotation) -> str:
        """解析HTTP方法"""
        annotation_name = getattr(annotation, 'name')
        method_mapping = {
            'PostMapping': 'POST',
            'GetMapping': 'GET',
            'PutMapping': 'PUT',
            'PatchMapping': 'PATCH',
            'DeleteMapping': 'DELETE',
            'RequestMapping': 'REQUEST'
        }
        return method_mapping.get(annotation_name, 'UNKNOWN')
    
    def _parse_url_from_annotation(self, annotation: Annotation) -> str:
        """从注解中解析URL"""
        annotation_element = getattr(annotation, 'element', None)
        
        if annotation_element is None:
            return ""
        
        # 处理直接字符串字面值
        if isinstance(annotation_element, Literal):
            return getattr(annotation_element, 'value', '').strip('"')
        
        # 处理列表形式的注解元素
        if isinstance(annotation_element, list):
            # 查找value或path属性
            for element in annotation_element:
                if isinstance(element, ElementValuePair):
                    name = getattr(element, 'name')
                    if name in ['value', 'path']:
                        value = getattr(element, 'value')
                        if isinstance(value, Literal):
                            return getattr(value, 'value', '').strip('"')
                        elif isinstance(value, ElementArrayValue):
                            # 处理数组值，取第一个
                            for _, literal in value.filter(Literal):
                                return getattr(literal, 'value', '').strip('"')
        
        return ""
    
    def _build_full_url(self, base_url: str, method_url: str) -> str:
        """构建完整的URL"""
        # 标准化URL
        base_url = self._standardize_url(base_url) if base_url else ""
        method_url = self._standardize_url(method_url) if method_url else ""
        
        # 移除base_url末尾的斜杠
        if base_url.endswith('/'):
            base_url = base_url[:-1]
        
        # 确保method_url以斜杠开头
        if method_url and not method_url.startswith('/'):
            method_url = '/' + method_url
        
        full_url = base_url + method_url
        
        # 替换路径参数为通配符
        full_url = re.sub(r'{\w*}', '{}', full_url)
        
        return full_url if full_url else "/"
    
    def _standardize_url(self, url: str) -> str:
        """标准化URL"""
        if not url:
            return ""
        
        result = url.strip('"').strip()
        if not result.startswith('/') and result:
            result = '/' + result
        return result
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'repo_path': self.repo_path,
            'total_files_processed': self._code_file_count,
            'controllers': [asdict(controller) for controller in self.controllers]
        }
    
    def to_json(self, indent: int = 2) -> str:
        """输出为JSON格式"""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)
    
    def save_to_file(self, output_path: str):
        """保存到JSON文件"""
        content = self.to_json()
        if not output_path.endswith('.json'):
            output_path += '.json'
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"结果已保存到: {output_path}")
    
    def print_summary(self):
        """打印分析结果摘要"""
        print(f"\n分析结果摘要:")
        print(f"仓库路径: {self.repo_path}")
        print(f"处理文件数: {self._code_file_count}")
        print(f"发现Controller数: {len(self.controllers)}")
        
        if self.controllers:
            print("\n发现的Controller:")
            for controller in self.controllers:
                api_count = len(controller.apis)
                print(f"  - {controller.class_name}: {api_count} 个API")
                print(f"    基础URL: {controller.base_url}")
                for api in controller.apis:
                    print(f"      {api.method:6} {api.url} -> {api.method_name}")