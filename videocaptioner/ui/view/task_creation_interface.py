# -*- coding: utf-8 -*-
import os
import sys
from urllib.parse import urlparse

from PyQt5.QtCore import QStandardPaths, Qt, pyqtSignal
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)
from qfluentwidgets import (
    BodyLabel,
    FluentIcon,
    HyperlinkButton,
    InfoBar,
    InfoBarPosition,
    LineEdit,
    ProgressBar,
    ToolButton,
)

from videocaptioner.config import APP_DISPLAY_NAME, APPDATA_PATH, ASSETS_PATH, VERSION
from videocaptioner.core.constant import (
    INFOBAR_DURATION_ERROR,
    INFOBAR_DURATION_INFO,
    INFOBAR_DURATION_SUCCESS,
    INFOBAR_DURATION_WARNING,
)
from videocaptioner.core.entities import (
    SupportedAudioFormats,
    SupportedVideoFormats,
)
from videocaptioner.ui.common.config import cfg
from videocaptioner.ui.thread.video_download_thread import VideoDownloadThread
from videocaptioner.ui.view.log_window import LogWindow

LOGO_PATH = ASSETS_PATH / "logo.png"


class TaskCreationInterface(QWidget):
    """
    任务创建界面类，用于创建和配置任务。
    """

    finished = pyqtSignal(str)  # 该信号用于在任务创建完成后通知主窗口

    def __init__(self, parent=None):
        super().__init__(parent)
        self.task = None
        self.log_window = None

        self.setObjectName("TaskCreationInterface")
        self.setAttribute(Qt.WA_StyledBackground, True)  # type: ignore
        self.setAcceptDrops(True)

        self.setup_ui()
        self.setup_values()
        self.setup_signals()



    def setup_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setObjectName("main_layout")
        self.main_layout.setContentsMargins(45, 30, 45, 25)
        self.main_layout.setSpacing(18)

        # 页面顶部标题
        self.setup_logo()

        # 文件导入区域
        self.setup_search_layout()

        # 状态和进度区域
        self.setup_status_layout()

        # 底部信息
        self.setup_info_label()

    def setup_logo(self):
        # 页面标题
        self.title_label = BodyLabel("欢迎使用智幕", self)
        self.title_label.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
            color: #FFFFFF;
        """)

        self.subtitle_label = BodyLabel(
            "智能视频字幕工作台，让字幕处理更加简单高效。",
            self
        )
        self.subtitle_label.setStyleSheet("""
            font-size: 14px;
            color: #A0A0A0;
        """)

        self.main_layout.addSpacing(35)
        self.main_layout.addWidget(
            self.title_label,
            0,
            Qt.AlignHCenter
        )
        self.main_layout.addWidget(
            self.subtitle_label,
            0,
            Qt.AlignHCenter
        )
        self.main_layout.addSpacing(25)

    def setup_search_layout(self):
        # 创建导入卡片
        self.upload_card = QWidget(self)
        self.upload_card.setObjectName("uploadCard")
        self.upload_card.setMaximumWidth(850)

        self.upload_card.setStyleSheet("""
            QWidget#uploadCard {
                background-color: #2B2B2B;
                border: 1px solid #3D3D3D;
                border-radius: 16px;
            }
        """)

        card_layout = QVBoxLayout(self.upload_card)
        card_layout.setContentsMargins(30, 28, 30, 28)
        card_layout.setSpacing(18)

        # 卡片标题
        self.upload_title = BodyLabel("创建新任务", self.upload_card)
        self.upload_title.setStyleSheet("""
            font-size: 21px;
            font-weight: bold;
            color: #FFFFFF;
            border: none;
        """)

        self.upload_desc = BodyLabel(
            "导入本地音视频文件，或输入在线视频链接。",
            self.upload_card
        )
        self.upload_desc.setStyleSheet("""
            font-size: 13px;
            color: #AAAAAA;
            border: none;
        """)

        card_layout.addWidget(self.upload_title)
        card_layout.addWidget(self.upload_desc)

        # 文件导入提示区域
        self.drop_label = BodyLabel(
            "选择或拖拽媒体文件",
            self.upload_card
        )
        self.drop_label.setAlignment(Qt.AlignCenter)
        self.drop_label.setMinimumHeight(90)
        self.drop_label.setStyleSheet("""
            font-size: 16px;
            font-weight: bold;
            color: #54D6A0;
            background-color: #252A30;
            border: 1px dashed #54A987;
            border-radius: 12px;
            padding: 15px;
        """)

        card_layout.addWidget(self.drop_label)

        # URL 和文件路径输入区域
        self.search_layout = QHBoxLayout()
        self.search_layout.setSpacing(12)

        self.search_input = LineEdit(self)
        self.search_input.setPlaceholderText(
            self.tr("请输入视频URL或本地文件路径")
        )
        self.search_input.setFixedHeight(46)
        self.search_input.setClearButtonEnabled(True)

        self.search_input.focusOutEvent = lambda e: super(
            LineEdit, self.search_input
        ).focusOutEvent(e)

        self.search_input.paintEvent = lambda e: super(
            LineEdit, self.search_input
        ).paintEvent(e)

        self.search_input.setStyleSheet(
            self.search_input.styleSheet()
            + """
            QLineEdit {
                border-radius: 10px;
                padding: 0 15px;
                background-color: #252A30;
                border: 1px solid #454545;
            }
            QLineEdit:focus {
                border: 1px solid #54D6A0;
            }
            """
        )

        # 文件选择按钮
        self.start_button = ToolButton(FluentIcon.FOLDER, self)
        self.start_button.setFixedSize(46, 46)
        self.start_button.setStyleSheet(
            self.start_button.styleSheet()
            + """
            QToolButton {
                border-radius: 12px;
                background-color: #36A879;
                border: none;
            }
            QToolButton:hover {
                background-color: #43BD8C;
            }
            QToolButton:pressed {
                background-color: #278C63;
            }
            """
        )

        self.search_layout.addWidget(self.search_input, 1)
        self.search_layout.addWidget(self.start_button)

        card_layout.addLayout(self.search_layout)

        # 使用说明
        self.tip_label = BodyLabel(
            "提示：支持拖拽文件，也可以点击文件夹按钮选择文件。",
            self.upload_card
        )
        self.tip_label.setStyleSheet("""
            font-size: 12px;
            color: #888888;
            border: none;
        """)

        card_layout.addWidget(self.tip_label)

        # 居中显示卡片
        self.main_layout.addWidget(
            self.upload_card,
            0,
            Qt.AlignHCenter
        )

    def setup_status_layout(self):
        self.status_layout = QVBoxLayout()
        self.status_layout.setContentsMargins(50, 0, 30, 5)
        self.status_layout.setAlignment(Qt.AlignBottom | Qt.AlignHCenter)  # type: ignore
        self.status_label = BodyLabel(self.tr("准备就绪"), self)
        self.status_label.setStyleSheet("font-size: 14px; color: #888888;")
        self.status_layout.addWidget(self.status_label, 0, Qt.AlignCenter)  # type: ignore
        self.progress_bar = ProgressBar(self)
        self.status_label.hide()
        self.progress_bar.hide()
        self.progress_bar.setFixedWidth(300)
        self.status_layout.addWidget(self.progress_bar, 0, Qt.AlignCenter)  # type: ignore

        self.main_layout.addStretch(1)
        self.main_layout.addLayout(self.status_layout)

    def setup_info_label(self):
        # 创建底部容器
        bottom_container = QWidget()
        bottom_layout = QHBoxLayout(bottom_container)
        bottom_layout.setContentsMargins(0, 0, 0, 0)

        # 创建日志按钮
        self.log_button = HyperlinkButton(url="", text=self.tr("查看日志"), parent=self)
        self.log_button.setStyleSheet(
            self.log_button.styleSheet()
            + """
            QPushButton {
                font-size: 12px;
                color: #2F8D63;
                text-decoration: underline;
            }
        """
        )

        self.info_label = BodyLabel(f"{APP_DISPLAY_NAME} · {VERSION}", self)
        self.info_label.setAlignment(Qt.AlignCenter)  # type: ignore
        self.info_label.setStyleSheet("font-size: 12px; color: #888888;")

        # 将组件添加到底部布局
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.info_label)
        bottom_layout.addWidget(self.log_button)
        bottom_layout.addStretch()

        self.main_layout.addStretch()
        self.main_layout.addWidget(bottom_container)

    def setup_signals(self):
        self.start_button.clicked.connect(self.on_start_clicked)
        self.search_input.textChanged.connect(self.on_search_input_changed)
        self.log_button.clicked.connect(self.show_log_window)

    def setup_values(self):
        self.search_input.setText("")

    def on_start_clicked(self):
        if self.start_button._icon == FluentIcon.FOLDER:
            desktop_path = QStandardPaths.writableLocation(
                QStandardPaths.DesktopLocation
            )
            file_dialog = QFileDialog()

            # 构建文件过滤器
            video_formats = " ".join(f"*.{fmt.value}" for fmt in SupportedVideoFormats)
            audio_formats = " ".join(f"*.{fmt.value}" for fmt in SupportedAudioFormats)
            filter_str = f"{self.tr('媒体文件')} ({video_formats} {audio_formats});;{self.tr('视频文件')} ({video_formats});;{self.tr('音频文件')} ({audio_formats})"

            file_path, _ = file_dialog.getOpenFileName(
                self, self.tr("选择媒体文件"), desktop_path, filter_str
            )
            if file_path:
                self.search_input.setText(file_path)
            return

        self.process()

    def on_search_input_changed(self):
        if self.search_input.text():
            self.start_button.setIcon(FluentIcon.PLAY)
        else:
            self.start_button.setIcon(FluentIcon.FOLDER)

    def dragEnterEvent(self, event):
        event.accept() if event.mimeData().hasUrls() else event.ignore()

    def dropEvent(self, event):
        files = [u.toLocalFile() for u in event.mimeData().urls()]
        for file_path in files:
            if not os.path.isfile(file_path):
                continue

            file_ext = os.path.splitext(file_path)[1][1:].lower()

            # 检查文件格式是否支持
            supported_formats = {fmt.value for fmt in SupportedVideoFormats} | {
                fmt.value for fmt in SupportedAudioFormats
            }
            is_supported = file_ext in supported_formats

            if is_supported:
                self.search_input.setText(file_path)
                self.status_label.setText(self.tr("导入成功"))
                InfoBar.success(
                    self.tr("导入成功"),
                    self.tr("导入媒体文件成功"),
                    duration=INFOBAR_DURATION_SUCCESS,
                    parent=self,
                )
                break
            else:
                InfoBar.error(
                    self.tr("格式错误") + file_ext,
                    self.tr("不支持该文件格式"),
                    duration=INFOBAR_DURATION_ERROR,
                    parent=self,
                )

    def create_task(self):
        search_input = self.search_input.text()
        if os.path.isfile(search_input):
            self._process_file(search_input)
        elif self._is_valid_url(search_input):
            self._process_url(search_input)
        else:
            InfoBar.error(
                self.tr("错误"),
                self.tr("请输入有效的文件路径或视频URL"),
                duration=INFOBAR_DURATION_ERROR,
                parent=self,
            )

    def _is_valid_url(self, url):
        try:
            result = urlparse(url)
            return result.scheme in ("http", "https") and bool(result.netloc)
        except ValueError:
            return False

    def _process_file(self, file_path):
        self.finished.emit(file_path)

    def _process_url(self, url):
        # 检测 cookies.txt 文件
        cookiefile_path = APPDATA_PATH / "cookies.txt"
        if not cookiefile_path.exists():
            InfoBar.warning(
                self.tr("警告"),
                self.tr("建议根据文档配置cookies.txt文件，以可以下载高清视频"),
                duration=INFOBAR_DURATION_WARNING,
                parent=self,
            )

        # 创建视频下载线程
        self.video_download_thread = VideoDownloadThread(url, str(cfg.work_dir.value))
        self.video_download_thread.finished.connect(self.on_video_download_finished)
        self.video_download_thread.progress.connect(self.on_create_task_progress)
        self.video_download_thread.error.connect(self.on_create_task_error)
        self.video_download_thread.start()

        InfoBar.info(
            self.tr("开始下载"),
            self.tr("开始下载视频..."),
            duration=INFOBAR_DURATION_INFO,
            parent=self,
        )

    def on_video_download_finished(self, video_file_path):
        """视频下载完成的回调函数"""
        if video_file_path:
            self.finished.emit(video_file_path)
            InfoBar.success(
                self.tr("下载成功"),
                self.tr("视频下载完成，开始自动处理..."),
                duration=INFOBAR_DURATION_SUCCESS,
                position=InfoBarPosition.BOTTOM,
                parent=self.parent(),
            )
        else:
            InfoBar.error(
                self.tr("错误"),
                self.tr("视频下载失败"),
                duration=INFOBAR_DURATION_ERROR,
                parent=self,
            )

    def on_create_task_progress(self, value, status):
        self.progress_bar.show()
        self.status_label.show()
        self.progress_bar.setValue(value)
        self.status_label.setText(status)

    def on_create_task_error(self, error):
        InfoBar.error(
            self.tr("错误"),
            self.tr(error),
            duration=INFOBAR_DURATION_ERROR,
            parent=self,
        )

    def set_task(self, task):
        self.task = task
        self.update_info()

    def update_info(self):
        if self.task:
            self.search_input.setText(self.task.file_path)

    def process(self):
        search_input = self.search_input.text()

        if os.path.isfile(search_input):
            self._process_file(search_input)
        elif self._is_valid_url(search_input):
            self._process_url(search_input)
        else:
            InfoBar.error(
                self.tr("错误"),
                self.tr("请输入音视频文件路径或URL"),
                duration=INFOBAR_DURATION_ERROR,
                parent=self,
            )

    def show_log_window(self):
        """显示日志窗口"""
        if self.log_window is None:
            self.log_window = LogWindow()
        if self.log_window.isHidden():
            self.log_window.show()
        else:
            self.log_window.activateWindow()

if __name__ == "__main__":
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)  # type: ignore
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)  # type: ignore

    app = QApplication(sys.argv)
    window = TaskCreationInterface()
    window.show()
    sys.exit(app.exec_())
