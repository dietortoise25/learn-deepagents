"""
FilesystemBackend —— 文件系统操作后端

提供对本地文件系统的读写、搜索、列举等基础能力。
所有工具函数均以静态方法形式暴露，可直接调用。
"""

import os
import glob as glob_module
from pathlib import Path


class FilesystemBackend:
    """文件系统后端：封装文件/目录的常用操作。"""

    # ================================================================
    # 初始化方法
    # ================================================================
    def __init__(self, root_path: str = "/") -> None:
        """
        构造 FilesystemBackend 实例。

        Parameters
        ----------
        root_path : str, default="/"
            工作根目录。所有相对路径都会基于此目录解析。
        """
        # 第 1 行：将用户传入的 root_path 参数保存到实例变量 self.root_path 中
        self.root_path = root_path

        # 第 2 行：使用 pathlib.Path 规范化路径，处理结尾斜杠、符号链接等情况
        self.root_path = str(Path(self.root_path).resolve())

        # 第 3 行：确保 self.root_path 以 "/" 结尾，方便后续路径拼接
        if not self.root_path.endswith(os.sep):
            self.root_path += os.sep

        # 第 4 行：检查 root_path 对应的目录是否存在，若不存在则创建它
        os.makedirs(self.root_path, exist_ok=True)

    # ================================================================
    # write_file —— 写入文件
    # ================================================================
    @staticmethod
    def write_file(file_path: str, content: str) -> str:
        """
        将 content 写入 file_path 指定的文件。
        若文件已存在则覆盖；若中间目录不存在则自动创建。

        Parameters
        ----------
        file_path : str
            目标文件的绝对路径。
        content : str
            待写入的文本内容。

        Returns
        -------
        str
            写入成功后的确认消息。
        """
        # 将路径字符串转为 Path 对象
        path = Path(file_path)

        # 确保目标文件所在的父目录存在
        path.parent.mkdir(parents=True, exist_ok=True)

        # 打开文件并以 UTF-8 编码写入内容（覆盖模式 'w'）
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

        return f"文件已写入: {file_path}"

    # ================================================================
    # read_file —— 读取文件
    # ================================================================
    @staticmethod
    def read_file(file_path: str, offset: int = 0, limit: int = 100) -> str:
        """
        读取指定文件的文本内容，支持分页（offset / limit）。

        Parameters
        ----------
        file_path : str
            待读取文件的绝对路径。
        offset : int, default=0
            从第几行开始读取（0 表示文件开头）。
        limit : int, default=100
            最多读取多少行。

        Returns
        -------
        str
            文件内容（行号前缀，形如 "1: ..."）。
        """
        # 以 UTF-8 编码读取文件全部行
        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        # 根据 offset 和 limit 截取需要的行片段
        selected = lines[offset: offset + limit]

        # 拼接返回：每行前附带行号（从 1 开始计数）
        return "".join(
            f"{i + 1}: {line}" for i, line in enumerate(selected, start=offset)
        )

    # ================================================================
    # ls —— 列出目录内容
    # ================================================================
    @staticmethod
    def ls(path: str = ".") -> list:
        """
        列出指定目录下的文件和子目录。

        Parameters
        ----------
        path : str, default="."
            待列举的目录路径（绝对或相对）。

        Returns
        -------
        list
            文件名/目录名列表。
        """
        # 用 os.listdir 获取目录下所有条目，再过滤掉隐藏文件（可选）
        entries = os.listdir(path)

        # 排序后返回，保证结果顺序稳定
        return sorted(entries)

    # ================================================================
    # glob —— 通配符搜索
    # ================================================================
    @staticmethod
    def glob(pattern: str, path: str = "/") -> list:
        """
        使用 Unix shell 风格的通配符搜索文件路径。

        支持的模式:
            *      —— 匹配任意字符（不含路径分隔符）
            **     —— 匹配任意目录层级
            ?      —— 匹配单个字符
            [abc]  —— 匹配方括号内的任一字符

        Parameters
        ----------
        pattern : str
            通配符模式，例如 "**/*.py" 或 "*.txt"。
        path : str, default="/"
            搜索起始根目录。

        Returns
        -------
        list
            匹配到的绝对路径列表。
        """
        # 拼接完整搜索模式
        full_pattern = str(Path(path) / pattern)

        # 使用 glob.glob 执行搜索，recursive=True 允许 ** 匹配多级目录
        return glob_module.glob(full_pattern, recursive=True)

    # ================================================================
    # grep —— 文本内容搜索
    # ================================================================
    @staticmethod
    def grep(pattern: str, path: str = ".", glob_pattern: str = "*",
             output_mode: str = "files_with_matches") -> list:
        """
        在指定目录的文件中搜索文本模式（逐行匹配）。

        Parameters
        ----------
        pattern : str
            要搜索的文本（区分大小写）。
        path : str, default="."
            搜索目录。
        glob_pattern : str, default="*"
            文件通配符过滤，例如 "*.py" 只搜 Python 文件。
        output_mode : str, default="files_with_matches"
            输出模式，可选:
            - "files_with_matches" : 仅返回包含匹配的文件路径
            - "content"            : 返回匹配行及其行号
            - "count"              : 返回每个文件的匹配行数

        Returns
        -------
        list
            搜索结果，格式取决于 output_mode。
        """
        # 收集符合 glob 条件的文件
        matched_files = glob_module.glob(
            str(Path(path) / glob_pattern), recursive=True
        )

        result = []

        for file_path in matched_files:
            # 跳过目录，只处理普通文件
            if not os.path.isfile(file_path):
                continue

            try:
                # 尝试以 UTF-8 读取文件
                with open(file_path, "r", encoding="utf-8") as f:
                    lines = f.readlines()
            except (UnicodeDecodeError, PermissionError):
                # 若解码失败或无权限则跳过
                continue

            # 在当前文件的所有行中搜索 pattern
            matched_lines = [
                (i, line) for i, line in enumerate(lines) if pattern in line
            ]

            if not matched_lines:
                continue

            # 根据 output_mode 决定输出格式
            if output_mode == "files_with_matches":
                result.append(file_path)
            elif output_mode == "content":
                for line_no, line in matched_lines:
                    # 返回 "文件路径:行号: 行内容" 格式
                    result.append(f"{file_path}:{line_no}: {line.rstrip()}")
            elif output_mode == "count":
                result.append(f"{file_path}: {len(matched_lines)}")

        return result
