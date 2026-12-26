"""Fluent-inspired desktop interface for scanning and managing Launchpad entries."""
from __future__ import annotations

from dataclasses import replace
from datetime import datetime
import json
import os
from pathlib import Path
import shutil

from PySide6.QtCore import QSettings, Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ..core import ConfigError, apply_plan, default_config_dir, launchpad_file, load_apps, plan_sync
from ..icons import prepare_plan_icons
from ..scanners.epic import DEFAULT_MANIFESTS
from ..scanners.start_menu import default_start_menu_folders
from ..scanners.steam import steam_root
from ..service import discover_apps
from .workers import TaskWorker
from .theme import stylesheet_for


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("YASB Launchpad Scanner")
        self.resize(1240, 820)
        self.setMinimumSize(980, 680)
        self.config_dir = default_config_dir()
        self.preferences = QSettings("Community Tools", "YASB Launchpad Scanner")
        # Migrate the previous built-in Start Menu fallback to the new default.
        # Preserve any custom fallback value chosen by the user.
        if self.preferences.value("groups/apps", None, type=str) == "Apps":
            self.preferences.setValue("groups/apps", "Other")
        self.theme_mode = self.preferences.value("appearance/theme", "Catppuccin", type=str)
        self.discovered = []
        self.automatic_groups: dict[str, str] = {}
        self.worker = None

        root = QWidget()
        root.setObjectName("root")
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(238)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(20, 28, 20, 22)
        side.setSpacing(10)

        brand = QLabel("YASB Launchpad Scanner")
        brand.setObjectName("brand")
        brand.setWordWrap(True)
        side.addWidget(brand)
        subtitle = QLabel("Community-built Launchpad Companion")
        subtitle.setObjectName("muted")
        subtitle.setWordWrap(True)
        side.addWidget(subtitle)
        side.addSpacing(28)

        self.stack = QStackedWidget()
        self.pages = [
            self._dashboard_page(),
            self._library_page(),
            self._backups_page(),
            self._settings_page(),
        ]
        labels = ["⌂    Overview", "▤    Library scanner", "⟲    Backups", "⚙    Settings"]
        self.nav_buttons = []
        for index, label in enumerate(labels):
            button = QPushButton(label)
            button.setObjectName("nav")
            button.setCheckable(True)
            button.clicked.connect(lambda checked=False, i=index: self.navigate(i))
            self.nav_buttons.append(button)
            side.addWidget(button)
        side.addStretch(1)
        foot = QLabel("Unofficial community project")
        foot.setObjectName("muted")
        side.addWidget(foot)

        for page in self.pages:
            self.stack.addWidget(page)
        layout.addWidget(sidebar)
        layout.addWidget(self.stack, 1)
        self.setCentralWidget(root)
        self.navigate(0)
        self.refresh_backups()
        self.apply_theme()

    def _card(self, title: str, description: str | None = None):
        frame = QFrame()
        frame.setObjectName("card")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(21, 19, 21, 19)
        layout.setSpacing(10)
        heading = QLabel(title)
        heading.setStyleSheet("font-size: 12pt; font-weight: 600;")
        layout.addWidget(heading)
        if description:
            detail = QLabel(description)
            detail.setObjectName("muted")
            detail.setWordWrap(True)
            layout.addWidget(detail)
        return frame, layout

    def _page_header(self, title: str, subtitle: str):
        layout = QVBoxLayout()
        layout.setContentsMargins(32, 30, 32, 30)
        layout.setSpacing(9)
        heading = QLabel(title)
        heading.setObjectName("pageTitle")
        detail = QLabel(subtitle)
        detail.setObjectName("muted")
        detail.setWordWrap(True)
        layout.addWidget(heading)
        layout.addWidget(detail)
        layout.addSpacing(14)
        return layout

    def _dashboard_page(self):
        page = QWidget()
        layout = self._page_header(
            "Good to see you.",
            "Find installed games and prepare clean entries for your YASB Launchpad.",
        )
        stats = QHBoxLayout()
        for title, detail in [
            ("Steam", "Discover installed games"),
            ("Epic Games", "Read launcher manifests"),
            ("Start Menu", "Optionally import shortcuts"),
        ]:
            card, _ = self._card(title, detail)
            stats.addWidget(card)
        layout.addLayout(stats)

        card, card_layout = self._card(
            "Ready when you are",
            "Scanning is read-only. Review the discovered entries before applying anything to YASB.",
        )
        button = QPushButton("Open library scanner")
        button.setObjectName("primary")
        button.clicked.connect(lambda: self.navigate(1))
        card_layout.addWidget(button, alignment=Qt.AlignLeft)
        layout.addWidget(card)
        layout.addStretch(1)
        page.setLayout(layout)
        page.setObjectName("content")
        return page

    def _library_page(self):
        page = QWidget()
        layout = self._page_header(
            "Library scanner",
            "Choose what to scan. Results stay in preview until you explicitly apply them.",
        )

        controls, controls_layout = self._card("Scan sources")
        source_row = QHBoxLayout()
        self.steam_enabled = QCheckBox("Steam")
        self.epic_enabled = QCheckBox("Epic Games")
        self.apps_enabled = QCheckBox("Start Menu apps")
        self.steam_enabled.setChecked(True)
        self.epic_enabled.setChecked(True)
        for control in (self.steam_enabled, self.epic_enabled, self.apps_enabled):
            source_row.addWidget(control)
        source_row.addStretch(1)
        controls_layout.addLayout(source_row)

        group_row = QHBoxLayout()
        group_row.addWidget(QLabel("Steam group"))
        self.steam_group_edit = QLineEdit(self.preferences.value("groups/steam", "Games", type=str))
        self.steam_group_edit.setMaximumWidth(150)
        group_row.addWidget(self.steam_group_edit)
        group_row.addSpacing(12)
        group_row.addWidget(QLabel("Epic group"))
        self.epic_group_edit = QLineEdit(self.preferences.value("groups/epic", "Games", type=str))
        self.epic_group_edit.setMaximumWidth(150)
        group_row.addWidget(self.epic_group_edit)
        group_row.addSpacing(12)
        group_row.addWidget(QLabel("Unknown app group"))
        self.apps_group_edit = QLineEdit(self.preferences.value("groups/apps", "Other", type=str))
        self.apps_group_edit.setMaximumWidth(150)
        group_row.addWidget(self.apps_group_edit)
        group_row.addStretch(1)
        controls_layout.addLayout(group_row)

        custom_group_row = QHBoxLayout()
        custom_group_row.addWidget(QLabel("Custom group"))
        self.custom_group_edit = QLineEdit()
        self.custom_group_edit.setPlaceholderText("Type a group name, e.g. Social or Utilities")
        self.custom_group_edit.setMaximumWidth(330)
        custom_group_row.addWidget(self.custom_group_edit)
        self.assign_group_button = QPushButton("Assign to checked apps")
        self.assign_group_button.clicked.connect(self.assign_group_to_selected)
        custom_group_row.addWidget(self.assign_group_button)
        custom_group_row.addStretch(1)
        controls_layout.addLayout(custom_group_row)

        recovery_row = QHBoxLayout()
        self.reset_selected_groups_button = QPushButton("Reset checked groups")
        self.reset_selected_groups_button.setToolTip("Remove custom groups from checked, ready applications.")
        self.reset_selected_groups_button.clicked.connect(self.reset_selected_groups)
        self.reset_all_groups_button = QPushButton("Reset all custom groups")
        self.reset_all_groups_button.setToolTip("Remove every saved per-app custom group.")
        self.reset_all_groups_button.clicked.connect(self.reset_all_custom_groups)
        self.reset_group_defaults_button = QPushButton("Reset group defaults")
        self.reset_group_defaults_button.setToolTip("Restore Games, Games, and Other as the source group defaults.")
        self.reset_group_defaults_button.clicked.connect(self.reset_group_defaults)
        recovery_row.addWidget(self.reset_selected_groups_button)
        recovery_row.addWidget(self.reset_all_groups_button)
        recovery_row.addWidget(self.reset_group_defaults_button)
        recovery_row.addStretch(1)
        controls_layout.addLayout(recovery_row)

        action_row = QHBoxLayout()
        self.scan_button = QPushButton("Scan libraries")
        self.scan_button.setObjectName("primary")
        self.scan_button.clicked.connect(self.start_scan)
        self.apply_button = QPushButton("Apply selected")
        self.apply_button.setEnabled(False)
        self.apply_button.clicked.connect(self.apply_selected)
        action_row.addWidget(self.scan_button)
        action_row.addWidget(self.apply_button)
        action_row.addStretch(1)
        controls_layout.addLayout(action_row)
        layout.addWidget(controls)

        self.scan_status = QLabel("No scan has been run yet.")
        self.scan_status.setObjectName("muted")
        layout.addWidget(self.scan_status)

        self.results = QTableWidget(0, 5)
        self.results.setHorizontalHeaderLabels(["", "Application", "Source", "Group", "Status"])
        self.results.verticalHeader().setVisible(False)
        self.results.setAlternatingRowColors(True)
        self.results.setSelectionBehavior(QTableWidget.SelectRows)
        self.results.setEditTriggers(QTableWidget.DoubleClicked | QTableWidget.EditKeyPressed | QTableWidget.SelectedClicked)
        header = self.results.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        self.results.cellChanged.connect(self._result_cell_changed)
        layout.addWidget(self.results, 1)
        page.setLayout(layout)
        page.setObjectName("content")
        return page

    def _backups_page(self):
        page = QWidget()
        layout = self._page_header(
            "Backup manager",
            "Restore an earlier Launchpad configuration. The current file is backed up first.",
        )
        card, card_layout = self._card("Available backups")
        self.backup_list = QListWidget()
        card_layout.addWidget(self.backup_list)
        buttons = QHBoxLayout()
        refresh = QPushButton("Refresh")
        refresh.clicked.connect(self.refresh_backups)
        restore = QPushButton("Restore selected")
        restore.setObjectName("primary")
        restore.clicked.connect(self.restore_selected_backup)
        buttons.addWidget(refresh)
        buttons.addWidget(restore)
        buttons.addStretch(1)
        card_layout.addLayout(buttons)
        layout.addWidget(card, 1)
        page.setLayout(layout)
        page.setObjectName("content")
        return page

    def _settings_page(self):
        page = QWidget()
        layout = self._page_header(
            "Settings",
            "The scanner uses your YASB configuration directory. You can open it here.",
        )
        appearance, appearance_layout = self._card(
            "Appearance",
            "Choose between a clean light theme, a neutral dark theme, and Catppuccin Mocha.",
        )
        theme_row = QHBoxLayout()
        theme_row.addWidget(QLabel("Theme"))
        self.theme_mode = self.theme_mode if self.theme_mode in ("Light", "Dark", "Catppuccin") else "Catppuccin"
        self.theme_group = QButtonGroup(self)
        self.theme_group.setExclusive(True)
        for mode in ("Light", "Dark", "Catppuccin"):
            option = QPushButton(mode)
            option.setObjectName("themeOption")
            option.setCheckable(True)
            option.setMinimumWidth(118)
            option.setMinimumHeight(40)
            self.theme_group.addButton(option)
            theme_row.addWidget(option)
            option.setChecked(mode == self.theme_mode)
            option.clicked.connect(lambda checked=False, selected=mode: self.set_theme_mode(selected))
        theme_row.addStretch(1)
        appearance_layout.addLayout(theme_row)
        layout.addWidget(appearance)

        card, card_layout = self._card("YASB configuration")
        self.config_path_label = QLabel(str(self.config_dir))
        self.config_path_label.setWordWrap(True)
        self.config_path_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        card_layout.addWidget(self.config_path_label)
        open_button = QPushButton("Open configuration folder")
        open_button.clicked.connect(self.open_config_folder)
        card_layout.addWidget(open_button, alignment=Qt.AlignLeft)
        layout.addWidget(card)

        license_card, license_layout = self._card(
            "Open-source licenses",
            "This application uses Qt for Python and Qt 6 under their applicable open-source licenses, including LGPLv3. Review the bundled notices and license terms.",
        )
        license_button = QPushButton("Open third-party license notices")
        license_button.clicked.connect(self.open_license_notices)
        license_layout.addWidget(license_button, alignment=Qt.AlignLeft)
        layout.addWidget(license_card)

        layout.addStretch(1)
        page.setLayout(layout)
        page.setObjectName("content")
        return page

    def open_license_notices(self):
        notice_file = Path(__file__).resolve().parents[2] / "THIRD-PARTY-NOTICES.md"
        if not notice_file.is_file():
            QMessageBox.warning(
                self,
                "License notices unavailable",
                "The third-party license notice file could not be found.",
            )
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(notice_file)))

    def apply_theme(self):
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance()
        if app is not None:
            app.setStyleSheet(stylesheet_for(self.theme_mode))

    def set_theme_mode(self, mode: str):
        self.theme_mode = mode
        self.preferences.setValue("appearance/theme", mode)
        self.apply_theme()

    def navigate(self, index: int):
        self.stack.setCurrentIndex(index)
        for position, button in enumerate(self.nav_buttons):
            button.setChecked(position == index)

    def _run_task(self, task, on_success):
        if self.worker and self.worker.isRunning():
            return
        self.worker = TaskWorker(task, self)
        self.worker.succeeded.connect(on_success)
        self.worker.failed.connect(self._show_error)
        self.worker.finished.connect(self._worker_finished)
        self.worker.start()

    def _worker_finished(self):
        self.scan_button.setEnabled(True)
        has_ready = any(
            self.results.item(row, 4) and self.results.item(row, 4).text() == "Ready"
            for row in range(self.results.rowCount())
        )
        self.apply_button.setEnabled(has_ready)

    def _show_error(self, message: str):
        QMessageBox.critical(self, "Operation failed", message)
        self.scan_status.setText("The operation could not be completed.")

    def start_scan(self):
        include_steam = self.steam_enabled.isChecked()
        include_epic = self.epic_enabled.isChecked()
        include_apps = self.apps_enabled.isChecked()
        if not any((include_steam, include_epic, include_apps)):
            QMessageBox.information(self, "Choose a source", "Select at least one source to scan.")
            return

        self.apply_button.setEnabled(False)
        self.scan_button.setEnabled(False)
        self.scan_status.setText("Scanning libraries…")

        steam_dir = steam_root() if include_steam else Path("__scanner_disabled_steam__")
        epic_dir = DEFAULT_MANIFESTS if include_epic else Path("__scanner_disabled_epic__")
        start_folders = default_start_menu_folders() if include_apps else []
        steam_group = self.steam_group_edit.text().strip() or "Games"
        epic_group = self.epic_group_edit.text().strip() or "Games"
        apps_group = self.apps_group_edit.text().strip() or "Other"
        self.preferences.setValue("groups/steam", steam_group)
        self.preferences.setValue("groups/epic", epic_group)
        self.preferences.setValue("groups/apps", apps_group)

        def task():
            return discover_apps(
                steam_dir=steam_dir,
                epic_dir=epic_dir,
                start_menu_folders=start_folders,
                include_start_menu=include_apps,
                steam_group=steam_group,
                epic_group=epic_group,
                apps_group=apps_group,
            )

        self._run_task(task, self._scan_complete)

    def _scan_complete(self, discovered):
        self.automatic_groups = {app.path: app.group for app in discovered}
        overrides = self._load_app_group_overrides()
        self.discovered = [replace(app, group=overrides.get(app.path, app.group)) for app in discovered]
        discovered = self.discovered
        try:
            existing = load_apps(launchpad_file(self.config_dir))
        except ConfigError as exc:
            self._show_error(str(exc))
            return
        plan = plan_sync(existing, discovered)
        duplicate_keys = {(item.title, item.path) for item in plan.duplicates}

        self.results.blockSignals(True)
        self.results.setRowCount(0)
        for app in discovered:
            row = self.results.rowCount()
            self.results.insertRow(row)
            duplicate = (app.title, app.path) in duplicate_keys
            check = QTableWidgetItem()
            # Keep duplicate rows selectable for grouping recovery. Apply still
            # filters duplicates through the sync plan, so they cannot be re-added.
            check.setFlags(Qt.ItemIsEnabled | Qt.ItemIsUserCheckable)
            check.setCheckState(Qt.Unchecked if duplicate else Qt.Checked)
            self.results.setItem(row, 0, check)
            self.results.setItem(row, 1, QTableWidgetItem(app.title))
            source = "Steam" if app.path.startswith("steam://") else (
                "Epic Games" if app.path.startswith("com.epicgames.") else "Start Menu"
            )
            self.results.setItem(row, 2, QTableWidgetItem(source))
            group_item = QTableWidgetItem(app.group)
            group_item.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsEditable)
            self.results.setItem(row, 3, group_item)
            self.results.setItem(row, 4, QTableWidgetItem("Already added" if duplicate else "Ready"))
        self.results.blockSignals(False)
        self.scan_status.setText(
            f"Found {len(discovered)} item(s) · {plan.addition_count} new · {len(plan.duplicates)} already present"
        )
        self.apply_button.setEnabled(plan.addition_count > 0)


    def _load_app_group_overrides(self) -> dict[str, str]:
        raw = self.preferences.value("groups/app_overrides", "{}")
        try:
            values = json.loads(raw) if isinstance(raw, str) else {}
        except (TypeError, json.JSONDecodeError):
            return {}
        return values if isinstance(values, dict) else {}

    def _save_app_group_override(self, app):
        overrides = self._load_app_group_overrides()
        overrides[app.path] = app.group
        self.preferences.setValue("groups/app_overrides", json.dumps(overrides, ensure_ascii=False))

    def _result_cell_changed(self, row: int, column: int):
        if column != 3 or row < 0 or row >= len(self.discovered):
            return
        item = self.results.item(row, 3)
        group = item.text().strip() if item else ""
        if not group:
            group = "Other"
            self.results.blockSignals(True)
            item.setText(group)
            self.results.blockSignals(False)
        self.discovered[row] = replace(self.discovered[row], group=group)
        self._save_app_group_override(self.discovered[row])

    def _save_app_group_overrides(self, overrides: dict[str, str]):
        self.preferences.setValue("groups/app_overrides", json.dumps(overrides, ensure_ascii=False))
        self.preferences.sync()

    def _confirm_group_reset(self, title: str, message: str) -> bool:
        answer = QMessageBox.question(
            self,
            title,
            message,
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        return answer == QMessageBox.Yes

    def reset_selected_groups(self):
        selected_rows = []
        for row, app in enumerate(self.discovered):
            check = self.results.item(row, 0)
            if check and check.checkState() == Qt.Checked:
                selected_rows.append(row)
        if not selected_rows:
            QMessageBox.information(
                self, "Nothing selected", "Select one or more ready applications to reset their groups."
            )
            return
        if not self._confirm_group_reset(
            "Reset selected groups?",
            f"Remove custom grouping from {len(selected_rows)} checked application(s) and restore their automatic groups?\n\n"
            "Ready rows are pre-checked after scanning. Uncheck any applications you want to keep customized before continuing.\n\n"
            "This only changes Scanner preferences. Your YASB Launchpad configuration will not be modified.",
        ):
            return

        overrides = self._load_app_group_overrides()
        self.results.blockSignals(True)
        for row in selected_rows:
            app = self.discovered[row]
            overrides.pop(app.path, None)
            group = self.automatic_groups.get(app.path, "Other")
            self.discovered[row] = replace(app, group=group)
            group_item = self.results.item(row, 3)
            if group_item:
                group_item.setText(group)
        self.results.blockSignals(False)
        self._save_app_group_overrides(overrides)
        self.scan_status.setText(f"Restored automatic groups for {len(selected_rows)} selected app(s).")

    def reset_all_custom_groups(self):
        overrides = self._load_app_group_overrides()
        if not overrides:
            QMessageBox.information(self, "No custom groups", "There are no saved per-app custom groups to reset.")
            return
        if not self._confirm_group_reset(
            "Reset all custom groups?",
            f"Remove all {len(overrides)} saved per-app custom group override(s) and restore automatic groups?\n\n"
            "This only changes Scanner preferences. Your YASB Launchpad configuration will not be modified.",
        ):
            return

        self.results.blockSignals(True)
        for row, app in enumerate(self.discovered):
            group = self.automatic_groups.get(app.path, app.group)
            self.discovered[row] = replace(app, group=group)
            group_item = self.results.item(row, 3)
            if group_item:
                group_item.setText(group)
        self.results.blockSignals(False)
        self._save_app_group_overrides({})
        self.scan_status.setText("All custom groups were cleared. Automatic categorization has been restored.")

    def reset_group_defaults(self):
        if not self._confirm_group_reset(
            "Reset group defaults?",
            "Restore the default source groups?\n\n"
            "Steam: Games\nEpic Games: Games\nUnknown apps: Other\n\n"
            "Saved per-app custom groups will not be changed.",
        ):
            return
        self.steam_group_edit.setText("Games")
        self.epic_group_edit.setText("Games")
        self.apps_group_edit.setText("Other")
        self.preferences.setValue("groups/steam", "Games")
        self.preferences.setValue("groups/epic", "Games")
        self.preferences.setValue("groups/apps", "Other")
        self.preferences.sync()
        self.scan_status.setText("Source group defaults restored. Scan again to refresh the preview.")

    def assign_group_to_selected(self):
        group = self.custom_group_edit.text().strip()
        if not group:
            QMessageBox.information(self, "Group name required", "Type a group name first.")
            return
        changed = 0
        self.results.blockSignals(True)
        for row, app in enumerate(self.discovered):
            check = self.results.item(row, 0)
            status = self.results.item(row, 4)
            if check and check.checkState() == Qt.Checked and status and status.text() == "Ready":
                self.results.item(row, 3).setText(group)
                self.discovered[row] = replace(app, group=group)
                self._save_app_group_override(self.discovered[row])
                changed += 1
        self.results.blockSignals(False)
        self.scan_status.setText(f"Assigned group '{group}' to {changed} selected app(s).")
        self.custom_group_edit.clear()

    def apply_selected(self):
        selected = []
        for row, app in enumerate(self.discovered):
            item = self.results.item(row, 0)
            if item and item.checkState() == Qt.Checked:
                selected.append(app)
        if not selected:
            QMessageBox.information(self, "Nothing selected", "Select at least one new item to apply.")
            return

        config_path = launchpad_file(self.config_dir)
        try:
            existing = load_apps(config_path)
        except ConfigError as exc:
            self._show_error(str(exc))
            return
        plan = plan_sync(existing, selected)
        if not plan.additions:
            QMessageBox.information(self, "No new entries", "All selected items are already in the Launchpad.")
            return
        added_count = plan.addition_count
        answer = QMessageBox.question(
            self,
            "Apply changes?",
            f"Add {added_count} item(s) to the YASB Launchpad?\n\n"
            "An existing apps.json will be backed up before it is replaced.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return

        self.scan_button.setEnabled(False)
        self.apply_button.setEnabled(False)
        self.scan_status.setText("Preparing icons and updating Launchpad…")

        def task():
            prepare_plan_icons(config_path.parent, plan, selected)
            return apply_plan(config_path, existing, plan)

        self._run_task(task, lambda result: self._apply_complete(result, added_count))

    def _apply_complete(self, result, added_count: int):
        backup = f"\nBackup: {result.backup_path}" if result.backup_path else ""
        QMessageBox.information(
            self,
            "Launchpad updated",
            f"Added {added_count} item(s).{backup}",
        )
        self.scan_status.setText(f"Saved Launchpad configuration: {result.config_path}")
        self.discovered = []
        self.automatic_groups = {}
        self.results.setRowCount(0)
        self.apply_button.setEnabled(False)
        self.refresh_backups()

    def refresh_backups(self):
        if not hasattr(self, "backup_list"):
            return
        self.backup_list.clear()
        folder = launchpad_file(self.config_dir).parent
        if folder.is_dir():
            for backup in sorted(folder.glob("apps.backup-*.json"), reverse=True):
                self.backup_list.addItem(str(backup))
        if self.backup_list.count() == 0:
            self.backup_list.addItem("No backups found")
            self.backup_list.item(0).setFlags(Qt.NoItemFlags)

    def restore_selected_backup(self):
        item = self.backup_list.currentItem()
        if item is None or item.text() == "No backups found":
            return
        backup = Path(item.text())
        target = launchpad_file(self.config_dir)
        try:
            load_apps(backup)
        except ConfigError as exc:
            self._show_error(f"Backup is not valid: {exc}")
            return
        answer = QMessageBox.question(
            self,
            "Restore backup?",
            f"Restore this backup?\n{backup.name}\n\nThe current configuration will also be backed up.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.is_file():
                stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
                shutil.copy2(target, target.with_name(f"apps.before-restore-{stamp}.json"))
            temporary = target.with_suffix(".restore.tmp")
            shutil.copy2(backup, temporary)
            os.replace(temporary, target)
        except OSError as exc:
            self._show_error(str(exc))
            return
        QMessageBox.information(self, "Backup restored", "The Launchpad configuration has been restored.")
        self.refresh_backups()

    def open_config_folder(self):
        folder = launchpad_file(self.config_dir).parent
        folder.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder)))
