# Standalone Java Controller Collector

这是一个独立的Java Controller分析工具，专门用于分析Java项目中的Controller类和API接口。

## 功能特性

- **专注Controller分析**: 只分析带有`@Controller`或`@RestController`注解的类
- **完整API信息**: 提取Controller中所有HTTP API的详细信息
- **分级结构输出**: 按照Controller类组织API列表，层次清晰
- **多种输出格式**: 支持JSON格式输出
- **CLI工具**: 通过命令行轻松使用

## 与原code_parser的区别

1. **专注性**: 只分析Controller，不处理FeignClient等消费端接口
2. **独立性**: 不依赖其他模块，可独立运行
3. **CLI支持**: 提供命令行工具，通过参数指定仓库路径
4. **结构化输出**: 输出包含class和API的分级结构

## 快速开始

1. 安装依赖：
```bash
pip install -r requirements.txt
```

2. 分析Java项目：
```bash
python cli.py /path/to/your/java/project
```

3. 查看结果：
```bash
cat controller_analysis.json
```

## 使用方法

### 基本用法

```bash
python cli.py /path/to/java/project
```

### 指定输出文件名

```bash
# 输出JSON格式
python cli.py /path/to/java/project --output my_analysis

# 同时在控制台打印结果
python cli.py /path/to/java/project --output my_analysis --print
```

### 参数说明

- `repo_path`: Java项目仓库的路径（必需）
- `--output, -o`: 输出文件名，不包含扩展名（默认: controller_analysis）
- `--print, -p`: 同时在控制台打印结果
- `--verbose, -v`: 详细输出模式

## 输出结构

### JSON格式示例

```json
{
  "repo_path": "/path/to/java/project",
  "total_files_processed": 25,
  "controllers": [
    {
      "class_name": "UserController",
      "base_url": "/api/users",
      "apis": [
        {
          "method": "GET",
          "url": "/api/users",
          "method_name": "getAllUsers"
        },
        {
          "method": "POST",
          "url": "/api/users",
          "method_name": "createUser"
        },
        {
          "method": "GET",
          "url": "/api/users/{}",
          "method_name": "getUserById"
        }
      ]
    }
  ]
}
```

## 支持的注解

### 类级别注解
- `@RestController`
- `@Controller`
- `@RequestMapping` (用于解析基础URL)

### 方法级别注解
- `@GetMapping`
- `@PostMapping`
- `@PutMapping`
- `@PatchMapping`
- `@DeleteMapping`
- `@RequestMapping`

## 依赖要求

- Python 3.7+
- javalang

## 安装依赖

### 使用pip安装

```bash
pip install -r requirements.txt
```

### 或者直接安装javalang

```bash
pip install javalang
```