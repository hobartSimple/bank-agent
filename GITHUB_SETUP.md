# GitHub 仓库设置指南

## 步骤 1: 在 GitHub 上创建新仓库

1. 访问 https://github.com/new
2. 填写仓库信息：
   - Repository name: `bank-agent` (或您喜欢的名称)
   - Description: `银行智能体应用 - MVP版本的AI银行助手`
   - 选择 Public 或 Private
   - **不要**勾选 "Initialize this repository with a README"（因为我们已经有了）
3. 点击 "Create repository"

## 步骤 2: 添加远程仓库并推送代码

创建仓库后，GitHub 会显示仓库URL，使用以下命令：

```bash
# 添加远程仓库（替换 YOUR_USERNAME 为您的GitHub用户名）
git remote add origin https://github.com/YOUR_USERNAME/bank-agent.git

# 或者使用SSH（如果您配置了SSH密钥）
# git remote add origin git@github.com:YOUR_USERNAME/bank-agent.git

# 推送代码到GitHub
git push -u origin main
```

## 快速命令（一键执行）

如果您已经创建了GitHub仓库，可以直接运行：

```bash
# 替换 YOUR_USERNAME 和 REPO_NAME
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git
git push -u origin main
```

## 后续更新代码

以后修改代码后，使用以下命令更新GitHub：

```bash
git add .
git commit -m "您的提交信息"
git push
```

