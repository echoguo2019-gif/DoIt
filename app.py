import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QGridLayout, QVBoxLayout,
    QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
    QAbstractItemView, QMenu, QInputDialog, QPushButton, QMessageBox,
    QDialog, QDialogButtonBox, QGraphicsDropShadowEffect, QCheckBox, QTextEdit,
)
from PySide6.QtCore import Qt, QTimer, QMimeData, QSize, QEvent, QRect, QPoint
from PySide6.QtGui import (
    QFont, QColor, QKeySequence, QShortcut, QScreen, QPainter, QPen,
    QBrush, QPainterPath, QLinearGradient, QDrag,
)

import database


# Design system
QUADRANT_BG = {
    0: "#FADCD9",  # warm blush
    1: "#D6E6F5",  # ice blue
    2: "#FFF0C9",  # cream gold
    3: "#D4EDDA",  # mint
}
QUADRANT_ACCENT = {
    0: "#E8574F",  # red accent
    1: "#4A90D9",  # blue accent
    2: "#D4A017",  # gold accent
    3: "#4CAF6E",  # green accent
}
QUADRANT_TITLE_BG = {
    0: "rgba(232, 87, 79, 0.12)",
    1: "rgba(74, 144, 217, 0.12)",
    2: "rgba(212, 160, 23, 0.12)",
    3: "rgba(76, 175, 110, 0.12)",
}

QUADRANT_TITLES = {
    0: "\u91cd\u8981\u53c8\u7dca\u6025",
    1: "\u91cd\u8981\u4e0d\u7dca\u6025",
    2: "\u7dca\u6025\u4e0d\u91cd\u8981",
    3: "\u4e0d\u91cd\u8981\u4e0d\u7dca\u6025",
}

WINDOW_BG = "#F5F5F7"
FONT_FAMILY = "-apple-system, 'SF Pro Text', 'Helvetica Neue', sans-serif"


class EditDialog(QDialog):
    """Clean inline-feeling edit dialog. Enter to save, Escape to cancel."""
    def __init__(self, parent=None, title="Edit", text="", placeholder=""):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(380)
        self.setStyleSheet("""
            QDialog { background: #FAFAFA; }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        lbl = QLabel(title)
        lbl.setStyleSheet("color: #1a1a1a; font-size: 14px; font-weight: 600;")
        layout.addWidget(lbl)

        self._edit = QTextEdit(self)
        self._edit.setPlainText(text)
        self._edit.setPlaceholderText(placeholder or "Type here...")
        self._edit.setAcceptRichText(False)
        self._edit.setTabChangesFocus(True)
        self._edit.setStyleSheet("""
            QTextEdit {
                padding: 10px 14px;
                font-size: 13px;
                color: #333;
                background: #fff;
                border: 1.5px solid #E2E2E6;
                border-radius: 10px;
                selection-background-color: rgba(0,0,0,0.08);
            }
            QTextEdit:focus {
                border-color: #B0B0BA;
            }
        """)
        self._edit.setMinimumHeight(40)
        self._edit.setMaximumHeight(120)
        self._edit.textChanged.connect(self._auto_resize)
        layout.addWidget(self._edit)

        # Hint
        hint = QLabel("Enter to save")
        hint.setStyleSheet("color: rgba(0,0,0,0.25); font-size: 11px;")

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(hint)
        btn_layout.addStretch()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.setStyleSheet("""
            QPushButton {
                padding: 7px 18px; border: 1px solid #E0E0E4; border-radius: 8px;
                background: #fff; color: #666; font-size: 12px; font-weight: 500;
            }
            QPushButton:hover { background: #F5F5F7; border-color: #ccc; }
        """)
        cancel_btn.clicked.connect(self.reject)
        save_btn = QPushButton("Save")
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.setStyleSheet("""
            QPushButton {
                padding: 7px 20px; border: none; border-radius: 8px;
                background: #2C2C2E; color: #fff; font-size: 12px; font-weight: 600;
            }
            QPushButton:hover { background: #444; }
        """)
        save_btn.clicked.connect(self.accept)
        btn_layout.addWidget(cancel_btn)
        btn_layout.addSpacing(6)
        btn_layout.addWidget(save_btn)
        layout.addLayout(btn_layout)

        self._edit.setFocus()
        # Move cursor to end
        cursor = self._edit.textCursor()
        from PySide6.QtGui import QTextCursor
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self._edit.setTextCursor(cursor)

        self._auto_resize()

    def _auto_resize(self):
        doc_height = self._edit.document().size().toSize().height() + 20
        clamped = max(40, min(120, doc_height))
        self._edit.setFixedHeight(clamped)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_Return, Qt.Key_Enter) and not event.modifiers():
            self.accept()
            return
        super().keyPressEvent(event)

    def get_text(self):
        return self._edit.toPlainText()


class _CheckMark(QWidget):
    """Minimal square checkbox — thin border, subtle checkmark on check."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self._checked = False
        self.setCursor(Qt.PointingHandCursor)
        self._callback = None

    def setChecked(self, val):
        self._checked = bool(val)
        self.update()

    def isChecked(self):
        return self._checked

    def stateChanged_connect(self, fn):
        self._callback = fn

    def mousePressEvent(self, event):
        self._checked = not self._checked
        self.update()
        if self._callback:
            self._callback(self._checked)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        # Draw box
        box = QRect(3, 3, 14, 14)
        pen = QPen(QColor(0, 0, 0, 70), 1.5)
        p.setPen(pen)
        p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(box, 3, 3)
        # Draw checkmark
        if self._checked:
            p.setPen(QPen(QColor(0, 0, 0, 120), 1.8))
            p.drawLine(6, 10, 9, 13)
            p.drawLine(9, 13, 14, 6)
        p.end()


class TaskItem:
    def __init__(self, task_id, quadrant, text, checked=False, note="", sort_order=0):
        self.id = task_id
        self.quadrant = quadrant
        self.text = text
        self.checked = bool(checked)
        self.note = note
        self.sort_order = sort_order


class TaskListWidget(QListWidget):
    def __init__(self, quadrant, parent=None):
        super().__init__(parent)
        self.quadrant = quadrant
        self.setDragDropMode(QAbstractItemView.DragDrop)
        self.setDefaultDropAction(Qt.CopyAction)
        self.setAcceptDrops(True)
        self.setDragEnabled(True)
        self.setDropIndicatorShown(False)
        self._dragged_task = None
        self._drop_indicator_row = -1
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._context_menu)
        self.itemDoubleClicked.connect(self._edit_item)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        bg = QUADRANT_BG[quadrant]
        self.setStyleSheet(f"""
            QListWidget {{
                background-color: {bg};
                border: none;
                outline: none;
                padding: 4px 6px;
            }}
            QListWidget::item {{
                background: transparent;
                border: none;
                padding: 0px;
                margin: 2px 0px;
            }}
            QListWidget::item:selected {{
                background: transparent;
            }}
            QListWidget::item:hover {{
                background: transparent;
            }}
            QScrollBar:vertical {{
                width: 6px;
                background: transparent;
                margin: 0;
            }}
            QScrollBar::handle:vertical {{
                background: rgba(0,0,0,0.15);
                border-radius: 3px;
                min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: rgba(0,0,0,0.25);
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0;
            }}
        """)

    def _get_main_window(self):
        w = self.parent()
        while w and not isinstance(w, MainWindow):
            w = w.parent()
        return w

    def startDrag(self, supportedActions):
        items = self.selectedItems()
        if not items:
            return
        item = items[0]
        task = item.data(Qt.UserRole)
        if not task:
            return
        self._dragged_task = task
        self._dragged_row = self.row(item)
        drag = QDrag(self)
        mime = QMimeData()
        mime.setText(str(task.id))
        drag.setMimeData(mime)
        drag.exec(Qt.CopyAction)

    def dragEnterEvent(self, event):
        if event.source() and isinstance(event.source(), TaskListWidget):
            event.setDropAction(Qt.CopyAction)
            event.accept()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        if event.source() and isinstance(event.source(), TaskListWidget):
            event.setDropAction(Qt.CopyAction)
            event.accept()
            idx = self.indexAt(event.position().toPoint())
            if idx.isValid():
                rect = self.visualItemRect(self.item(idx.row()))
                if event.position().toPoint().y() > rect.center().y():
                    self._drop_indicator_row = idx.row() + 1
                else:
                    self._drop_indicator_row = idx.row()
            else:
                self._drop_indicator_row = self.count()
            self.viewport().update()
        else:
            event.ignore()

    def dragLeaveEvent(self, event):
        self._drop_indicator_row = -1
        self.viewport().update()
        super().dragLeaveEvent(event)

    def dropEvent(self, event):
        source = event.source()
        if not source or not isinstance(source, TaskListWidget):
            event.ignore()
            return

        task = source._dragged_task
        dragged_row = source._dragged_row
        if task is None or dragged_row is None:
            event.ignore()
            return

        drop_pos = self._drop_indicator_row
        if drop_pos < 0:
            drop_pos = self.count()

        source.takeItem(dragged_row)

        if source is self and drop_pos > dragged_row:
            drop_pos -= 1
        if drop_pos < 0:
            drop_pos = 0
        if drop_pos > self.count():
            drop_pos = self.count()

        task.quadrant = self.quadrant
        new_item = self._create_list_item(task)
        self.insertItem(drop_pos, new_item)
        self.setItemWidget(new_item, self._create_item_widget(task, new_item))

        mw = self._get_main_window()
        if mw:
            mw._reorder_checked_to_bottom(self)

        source._dragged_task = None
        source._dragged_row = None
        self._drop_indicator_row = -1
        self.viewport().update()

        event.setDropAction(Qt.CopyAction)
        event.accept()

    def paintEvent(self, event):
        super().paintEvent(event)
        if self._drop_indicator_row < 0:
            return
        painter = QPainter(self.viewport())
        painter.setRenderHint(QPainter.Antialiasing)

        accent = QColor(QUADRANT_ACCENT[self.quadrant])
        accent.setAlpha(200)
        pen = QPen(accent, 2.5)
        painter.setPen(pen)

        if self._drop_indicator_row < self.count():
            rect = self.visualItemRect(self.item(self._drop_indicator_row))
            y = rect.top()
        elif self.count() > 0:
            rect = self.visualItemRect(self.item(self.count() - 1))
            y = rect.bottom()
        else:
            y = 4

        margin = 8
        w = self.viewport().width() - margin * 2
        painter.drawLine(margin, y, margin + w, y)

        painter.setBrush(accent)
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QPoint(margin, y), 4, 4)
        painter.drawEllipse(QPoint(margin + w, y), 4, 4)
        painter.end()

    def _create_list_item(self, task):
        item = QListWidgetItem()
        item.setData(Qt.UserRole, task)
        item.setSizeHint(QSize(0, 36))
        item.setFlags(item.flags() | Qt.ItemIsDragEnabled)
        return item

    def _create_item_widget(self, task, list_item):
        accent = QUADRANT_ACCENT[self.quadrant]
        # Outer wrapper for the card look
        card = QWidget()
        card.setObjectName("taskCard")
        if task.checked:
            card.setStyleSheet("""
                QWidget#taskCard {
                    background: rgba(255,255,255,0.35);
                    border-radius: 8px;
                }
            """)
        else:
            card.setStyleSheet("""
                QWidget#taskCard {
                    background: rgba(255,255,255,0.65);
                    border-radius: 8px;
                }
                QWidget#taskCard:hover {
                    background: rgba(255,255,255,0.85);
                }
            """)

        layout = QHBoxLayout(card)
        layout.setContentsMargins(8, 4, 6, 4)
        layout.setSpacing(8)

        # Minimal checkbox — thin border, subtle checkmark
        cb = _CheckMark()
        cb.setChecked(task.checked)
        cb.setFixedSize(20, 20)

        # Task text
        label = QLabel(task.text)
        label.setFont(QFont(".AppleSystemUIFont", 13))
        if task.checked:
            label.setStyleSheet("""
                color: rgba(0,0,0,0.3);
                text-decoration: line-through;
                background: transparent;
            """)
        else:
            label.setStyleSheet("color: #2C2C2E; background: transparent;")

        # Note dot
        note_dot = QLabel()
        note_dot.setFixedSize(8, 8)
        if task.note:
            note_dot.setStyleSheet(f"""
                background: {accent};
                border-radius: 4px;
            """)
        else:
            note_dot.setStyleSheet("background: transparent;")

        # Delete button
        delete_btn = QPushButton("\u00d7")
        delete_btn.setFixedSize(22, 22)
        delete_btn.setCursor(Qt.PointingHandCursor)
        delete_btn.setStyleSheet(f"""
            QPushButton {{
                border: none;
                color: rgba(0,0,0,0.0);
                font-size: 16px;
                font-weight: 500;
                background: transparent;
                border-radius: 11px;
            }}
            QPushButton:hover {{
                color: {accent};
                background: rgba(0,0,0,0.06);
            }}
        """)

        layout.addWidget(cb)
        layout.addWidget(label, 1)
        layout.addWidget(note_dot)
        layout.addWidget(delete_btn)

        def on_check(state):
            task.checked = bool(state)
            if task.checked:
                label.setStyleSheet("color: rgba(0,0,0,0.3); text-decoration: line-through; background: transparent;")
                card.setStyleSheet('QWidget#taskCard { background: rgba(255,255,255,0.35); border-radius: 8px; }')
            else:
                label.setStyleSheet("color: #2C2C2E; background: transparent;")
                card.setStyleSheet('QWidget#taskCard { background: rgba(255,255,255,0.65); border-radius: 8px; }')
            mw = self._get_main_window()
            if mw:
                mw._reorder_checked_to_bottom(self)

        def on_delete():
            row = self.row(list_item)
            if row >= 0:
                self.takeItem(row)

        cb.stateChanged_connect(on_check)
        delete_btn.clicked.connect(on_delete)

        return card

    def add_task(self, task):
        item = self._create_list_item(task)
        insert_pos = self.count()
        if not task.checked:
            for i in range(self.count()):
                existing = self.item(i).data(Qt.UserRole)
                if existing and existing.checked:
                    insert_pos = i
                    break
        self.insertItem(insert_pos, item)
        self.setItemWidget(item, self._create_item_widget(task, item))
        return item

    def _edit_item(self, list_item):
        task = list_item.data(Qt.UserRole)
        if not task:
            return
        dlg = EditDialog(self, "Edit Task", task.text, "Task name...")
        if dlg.exec() == QDialog.Accepted and dlg.get_text().strip():
            task.text = dlg.get_text().strip()
            self.setItemWidget(list_item, self._create_item_widget(task, list_item))

    def _context_menu(self, pos):
        item = self.itemAt(pos)
        if not item:
            return
        task = item.data(Qt.UserRole)
        if not task:
            return

        accent = QUADRANT_ACCENT[self.quadrant]
        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{
                background: rgba(255,255,255,0.95);
                color: #333;
                border: 1px solid rgba(0,0,0,0.08);
                border-radius: 10px;
                padding: 6px;
                font-size: 13px;
            }}
            QMenu::item {{
                color: #333;
                padding: 8px 24px 8px 16px;
                border-radius: 6px;
            }}
            QMenu::item:selected {{
                background: {accent}18;
                color: {accent};
            }}
        """)

        if task.note:
            edit_note = menu.addAction("Edit Note")
            view_note = menu.addAction("View Note")
            del_note = menu.addAction("Delete Note")
        else:
            edit_note = menu.addAction("Add Note")
            view_note = None
            del_note = None

        action = menu.exec(self.mapToGlobal(pos))
        if action == edit_note:
            dlg = EditDialog(self, "Note", task.note, "Enter a note...")
            if dlg.exec() == QDialog.Accepted:
                task.note = dlg.get_text()
                self.setItemWidget(item, self._create_item_widget(task, item))
        elif action == view_note and view_note:
            QMessageBox.information(self, "Note", task.note)
        elif action == del_note and del_note:
            task.note = ""
            self.setItemWidget(item, self._create_item_widget(task, item))

    def get_all_tasks(self):
        tasks = []
        for i in range(self.count()):
            task = self.item(i).data(Qt.UserRole)
            if task:
                task.sort_order = i
                task.quadrant = self.quadrant
                tasks.append(task)
        return tasks


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DoIt")
        self._next_id = 1

        screen = QApplication.primaryScreen().availableGeometry()
        w = screen.width() // 2
        h = screen.height() // 2
        x = screen.x() + (screen.width() - w) // 2
        y = screen.y() + (screen.height() - h) // 2
        self.setGeometry(x, y, w, h)
        self.setMinimumSize(500, 400)

        self.setStyleSheet(f"QMainWindow {{ background: {WINDOW_BG}; }}")

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(8, 8, 8, 0)
        main_layout.setSpacing(0)

        # Input field
        self._input = QLineEdit()
        self._input.setPlaceholderText("Type to add a task...")
        self._input.setVisible(False)
        self._input.setStyleSheet("""
            QLineEdit {
                background: rgba(255,255,255,0.85);
                border: 1.5px solid rgba(0,0,0,0.1);
                border-radius: 8px;
                padding: 8px 14px;
                font-size: 13px;
                color: #333;
            }
            QLineEdit:focus {
                border-color: rgba(232, 87, 79, 0.4);
                background: #fff;
            }
        """)
        self._input.returnPressed.connect(self._add_task_from_input)

        # Grid
        grid = QGridLayout()
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(6)

        self._lists = {}
        positions = {0: (0, 0), 1: (0, 1), 2: (1, 0), 3: (1, 1)}
        for q, (r, c) in positions.items():
            container = QWidget()
            container.setObjectName(f"quad{q}")
            bg = QUADRANT_BG[q]
            accent = QUADRANT_ACCENT[q]
            container.setStyleSheet(f"""
                QWidget#quad{q} {{
                    background-color: {bg};
                    border-radius: 14px;
                }}
            """)
            layout = QVBoxLayout(container)
            layout.setContentsMargins(0, 0, 0, 6)
            layout.setSpacing(0)

            # Title
            title_bar = QWidget()
            title_bar.setStyleSheet("background: transparent;")
            title_layout = QHBoxLayout(title_bar)
            title_layout.setContentsMargins(14, 10, 14, 6)

            # Accent dot
            dot = QLabel()
            dot.setFixedSize(8, 8)
            dot.setStyleSheet(f"background: {accent}; border-radius: 4px;")
            title_layout.addWidget(dot)
            title_layout.addSpacing(6)

            title = QLabel(QUADRANT_TITLES[q])
            title.setFont(QFont(".AppleSystemUIFont", 12, QFont.DemiBold))
            title.setStyleSheet(f"color: {accent}; background: transparent; letter-spacing: 0.5px;")
            title_layout.addWidget(title)
            title_layout.addStretch()

            layout.addWidget(title_bar)

            if q == 0:
                input_wrapper = QWidget()
                input_wrapper.setStyleSheet("background: transparent;")
                iw_layout = QVBoxLayout(input_wrapper)
                iw_layout.setContentsMargins(8, 0, 8, 4)
                iw_layout.addWidget(self._input)
                layout.addWidget(input_wrapper)

            task_list = TaskListWidget(q, self)
            self._lists[q] = task_list
            layout.addWidget(task_list, 1)

            grid.addWidget(container, r, c)

        main_layout.addLayout(grid, 1)

        # Bottom bar
        bottom = QWidget()
        bottom.setFixedHeight(36)
        bottom.setStyleSheet("background: transparent;")
        bottom_layout = QHBoxLayout(bottom)
        bottom_layout.setContentsMargins(12, 4, 12, 6)
        bottom_layout.addStretch()
        save_btn = QPushButton("\u2318S to save")
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.setStyleSheet("""
            QPushButton {
                border: none;
                color: rgba(0,0,0,0.3);
                font-size: 11px;
                padding: 4px 12px;
                background: transparent;
                border-radius: 6px;
                letter-spacing: 0.3px;
            }
            QPushButton:hover {
                background: rgba(0,0,0,0.04);
                color: rgba(0,0,0,0.5);
            }
        """)
        save_btn.clicked.connect(self._save_to_db)
        bottom_layout.addWidget(save_btn)
        main_layout.addWidget(bottom)

        # Cmd+S
        shortcut = QShortcut(QKeySequence("Ctrl+S"), self)
        shortcut.activated.connect(self._save_to_db)

        # Auto-save 30 min
        self._autosave_timer = QTimer(self)
        self._autosave_timer.timeout.connect(self._save_to_db)
        self._autosave_timer.start(30 * 60 * 1000)

        self._load_from_db()

        self._typing_active = False
        QApplication.instance().installEventFilter(self)

    def eventFilter(self, obj, event):
        if event.type() == QEvent.KeyPress:
            if self._input.hasFocus():
                if event.key() == Qt.Key_Escape:
                    self._input.clear()
                    self._input.setVisible(False)
                    self._typing_active = False
                    return True
                return False

            active_modal = QApplication.activeModalWidget()
            if active_modal:
                return False
            active_popup = QApplication.activePopupWidget()
            if active_popup:
                return False
            focused = QApplication.focusWidget()
            if focused and focused is not self._input and not isinstance(focused, TaskListWidget):
                return False

            if (
                not self._input.isVisible()
                and event.text()
                and event.text().isprintable()
                and not event.modifiers() & (Qt.ControlModifier | Qt.MetaModifier)
            ):
                self._input.setVisible(True)
                self._input.setFocus()
                self._input.setText(event.text())
                self._typing_active = True
                return True

            if event.key() == Qt.Key_Escape and self._input.isVisible():
                self._input.clear()
                self._input.setVisible(False)
                self._typing_active = False
                return True

        return super().eventFilter(obj, event)

    def _add_task_from_input(self):
        text = self._input.text().strip()
        if not text:
            return
        task = TaskItem(self._next_id, 0, text)
        self._next_id += 1
        self._lists[0].add_task(task)
        self._input.clear()
        self._input.setVisible(False)
        self._typing_active = False

    def _reorder_checked_to_bottom(self, list_widget):
        tasks = list_widget.get_all_tasks()
        unchecked = [t for t in tasks if not t.checked]
        checked = [t for t in tasks if t.checked]
        all_ordered = unchecked + checked
        list_widget.clear()
        for task in all_ordered:
            list_widget.add_task(task)

    def _save_to_db(self):
        all_tasks = []
        for q in range(4):
            tasks = self._lists[q].get_all_tasks()
            for t in tasks:
                all_tasks.append((t.id, t.quadrant, t.text, int(t.checked), t.note, t.sort_order))
        database.save_all_tasks(all_tasks)

    def _load_from_db(self):
        rows = database.load_tasks()
        max_id = 0
        for row in rows:
            task_id, quadrant, text, checked, note, sort_order = row
            if task_id > max_id:
                max_id = task_id
            task = TaskItem(task_id, quadrant, text, checked, note, sort_order)
            if 0 <= quadrant <= 3:
                self._lists[quadrant].add_task(task)
        self._next_id = max_id + 1

    def closeEvent(self, event):
        self._save_to_db()
        super().closeEvent(event)


def main():
    database.init_db()
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
