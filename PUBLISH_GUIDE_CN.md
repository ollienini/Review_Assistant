# 如何将项目发布到 GitHub

您已经拥有了一份完整的工程代码（包含后端 `review_assistant` 和前端 `my-vibe-app`）。以下是将整个项目发布到 GitHub 私有或公开仓库的详细步骤。

## 1. 准备工作

我已经为您在项目根目录创建了 `.gitignore` 文件，它会自动忽略不必要的系统文件、虚拟环境和数据库数据。

### 重要提示：处理嵌套仓库
由于 `my-vibe-app` 文件夹内可能包含独立的 `.git` 目录（嵌套仓库），为了将其作为本项目的一部分直接提交，建议先移除它。

**请在终端执行以下命令（如果 `my-vibe-app` 下存在 `.git` 文件夹）：**

Windows (CMD):
```cmd
cd my-vibe-app
rmdir /s /q .git
cd ..
```

或者手动在资源管理器中删除 `my-vibe-app` 目录下的隐藏文件夹 `.git`。

## 2. 初始化本地仓库

在项目根目录 (`review_assistant`) 打开终端（Terminal），执行以下命令：

```bash
# 1. 初始化 Git 仓库
git init

# 2. 添加所有文件到暂存区
git add .

# 3. 提交代码
git commit -m "Initial commit: Review Assistant v1.0"
```

## 3. 在 GitHub 上创建仓库

1.  登录 [GitHub](https://github.com)。
2.  点击右上角的 **+** 号 -> **New repository**。
3.  **Repository name**: 输入项目名称，例如 `review-assistant`。
4.  **Description** (可选): 输入项目描述，例如 "AI-powered Review Assistant with Voice Support"。
5.  **Visibility**: 选择 **Public** (公开) 或 **Private** (私有)。
6.  **Initialize this repository with**: **不要** 勾选任何选项（因为我们已经有本地代码了）。
7.  点击 **Create repository**。

## 4. 推送代码到 GitHub

在 GitHub 仓库创建成功后的页面上，找到 **“…or push an existing repository from the command line”** 这一栏，复制其中的命令，在您的终端中执行。

通常是以下三条命令：

```bash
# 1. 关联远程仓库 (将 YourUsername 替换为您的 GitHub 用户名)
git remote add origin https://github.com/YourUsername/review-assistant.git

# 2. 重命名主分支为 main (如果当前不是 main)
git branch -M main

# 3. 推送到远程仓库
git push -u origin main
```

## 5. 后续更新

以后每次修改代码后，只需执行：

```bash
git add .
git commit -m "描述修改内容"
git push
```

---
**恭喜！您的项目已成功发布到 GitHub。**
