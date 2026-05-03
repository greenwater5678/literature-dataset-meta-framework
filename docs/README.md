# 文献知识库高质量数据集 v1.0.0
 
> 维度对应：基本信息（TC609《质量评测规范》四维度之一，目标 ≥ 90 分）
 
## 📋 基本信息
 
| 项目 | 内容 |
|---|---|
| 数据集名称 | 文献知识库高质量数据集 (Literature Knowledge Base HQDS) |
| 版本 | 1.0.0 |
| 发布日期 | 2026-05-03 |
| 规模 | 10,000 条文献记录（首发版） |
| 格式 | JSON Lines (UTF-8，每行一条记录) |
| 总大小 | ~4.8 GB（含全文路径引用） |
| 压缩包大小 | ~1.2 GB (gzip) |
| 许可协议 | 见 `LICENSE` 文件 |
| 标准遵循 | TC609-5-2025-01/02/03/04，NDI-TR-2025-04，GB/T 7408.1-2023 |
 
## 📁 文件结构

 
## 🚀 快速开始
 
### 访问渠道
- 主镜像：https://data.tc609.org.cn/literature/v1.0.0/
- 备用镜像：https://mirror.example.com/tc609/literature/v1.0.0/
- Git LFS：`git clone https://gitlab.example.com/tc609/literature-dataset.git`
 
### 下载与校验
 
```bash
# 下载
wget https://data.tc609.org.cn/literature/v1.0.0/literature_dataset_v1.0.0.tar.gz
 
# 解压
tar -xzvf literature_dataset_v1.0.0.tar.gz
 
# 校验完整性（SHA-256）
sha256sum -c MANIFEST.json