from PySide6.QtWidgets import QMainWindow, QHeaderView, QMessageBox
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QAbstractTableModel, Qt

from database import get_all_sources, insert_source, update_source, delete_source


# Класс для отображения данных в QTableView
class SourceTableModel(QAbstractTableModel):
    def __init__(self, data):
        super().__init__()
        self._data = data
        self.header_labels = ["URL источника", "Имя", "Время индексации"]

    def rowCount(self, parent=None):
        # Возвращает количество строк
        return len(self._data)

    def columnCount(self, parent=None):
        # Возвращает количество столбцов 
        return len(self.header_labels)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole:
            # Преобразование данных в строку
            value = self._data[index.row()][index.column()]
            return str(value) if value is not None else "N/A"
        return None

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            return self.header_labels[section]
        return None


# Главный класс окна
class SourceCRUDWindow:
    def __init__(self):
        # Загрузка интерфейса
        self.ui = QUiLoader().load("resources/source_crud.ui")
        
        # Связывание кнопок с функциями
        self.ui.btn_refresh.clicked.connect(self.load_data)
        self.ui.btn_add.clicked.connect(self.handle_add_source)
        self.ui.btn_update.clicked.connect(self.handle_update_source)
        self.ui.btn_delete.clicked.connect(self.handle_delete_source)
        
        # Обработка клика по таблице для заполнения полей
        self.ui.tableView.clicked.connect(self.populate_inputs)

        # Инициализация: загрузка данных при запуске
        self.load_data()

    def show(self):
        self.ui.show()

    def load_data(self):
        data = get_all_sources()

        model = SourceTableModel(data)
        self.ui.tableView.setModel(model)

        # Автоматическая растяжка столбцов
        self.ui.tableView.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )


    def populate_inputs(self, index):
        row = index.row()
        # Получаем данные из модели
        model = self.ui.tableView.model()
        if row < len(model._data):
            row_data = model._data[row]
            # row_data: (base_url, name, last_indexing_datetime)
            self.ui.base_url.setText(str(row_data[0]))
            self.ui.name.setText(str(row_data[1]))

    def get_selected_row_data(self):
        selection_model = self.ui.tableView.selectionModel()
        if not selection_model.hasSelection():
            return None
        
        index = selection_model.currentIndex()
        row = index.row()
        model = self.ui.tableView.model()
        if row < len(model._data):
            return model._data[row]
        return None

    def handle_add_source(self):
        url = self.ui.base_url.text()
        name = self.ui.name.text()

        if not url or not name:
            QMessageBox.warning(self.ui, "Ошибка", "URL и Имя не могут быть пустыми.")
            return

        if insert_source(url, name):
            QMessageBox.information(self.ui, "Успех", "Источник добавлен.")
            # Очистка полей
            self.ui.base_url.clear()
            self.ui.name.clear()
            self.load_data()
        else:
            QMessageBox.critical(self.ui, "Ошибка БД", "Не удалось добавить источник. Проверьте консоль.")

    def handle_update_source(self):
        row_data = self.get_selected_row_data()
        if not row_data:
            QMessageBox.warning(self.ui, "Ошибка", "Выберите строку для обновления.")
            return

        old_base_url = row_data[0] # Старый URL нужен для WHERE
        new_url = self.ui.base_url.text()
        new_name = self.ui.name.text()

        if not new_url or not new_name:
            QMessageBox.warning(self.ui, "Ошибка", "URL и Имя не могут быть пустыми.")
            return

        if update_source(old_base_url, new_url, new_name):
            QMessageBox.information(self.ui, "Успех", "Источник обновлен.")
            self.ui.base_url.clear()
            self.ui.name.clear()
            self.load_data()
        else:
            QMessageBox.critical(self.ui, "Ошибка БД", "Не удалось обновить источник.")

    def handle_delete_source(self):
        row_data = self.get_selected_row_data()
        if not row_data:
            QMessageBox.warning(self.ui, "Ошибка", "Выберите строку для удаления.")
            return

        base_url = row_data[0]
        
        confirm = QMessageBox.question(
            self.ui, "Подтверждение", 
            f"Вы уверены, что хотите удалить источник '{base_url}'?",
            QMessageBox.Yes | QMessageBox.No
        )

        if confirm == QMessageBox.Yes:
            if delete_source(base_url):
                QMessageBox.information(self.ui, "Успех", "Источник удален.")
                self.ui.base_url.clear()
                self.ui.name.clear()
                self.load_data()
            else:
                QMessageBox.critical(self.ui, "Ошибка БД", "Не удалось удалить источник.")