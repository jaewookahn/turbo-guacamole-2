from calibre.gui2.actions import InterfaceAction
from calibre.gui2 import error_dialog, question_dialog
from calibre.ebooks.metadata.meta import get_metadata
from calibre.utils.logging import Log

class InsertPageCountAction(InterfaceAction):
    name = 'Insert Page Count'

    def genesis(self):
        # Create the action (button) in the toolbar
        icon = get_icon('images/icon.png') # Replace with actual path to your icon
        self.qaction.setIcon(icon)
        self.qaction.triggered.connect(self.insert_page_count)

    def insert_page_count(self):
        db = self.gui.library_view.model().db
        book_ids = self.gui.library_view.get_selected_ids()

        if not book_ids:
            error_dialog(self.gui, 'No Book Selected', 'Please select a book to insert page count.', show=True)
            return

        for book_id in book_ids:
            try:
                mi = db.get_metadata(book_id, index_is_id=True)
                fmt = db.formats(book_id)
                if not fmt:
                    continue

                # Assuming the EPUB format, for simplicity
                if 'EPUB' in fmt:
                    book_path = db.format_abspath(book_id, 'EPUB')
                    page_count = self.calculate_page_count(book_path)
                    mi.set('#page_count', str(page_count))  # Add or update the custom metadata field for page count
                    db.set_metadata(book_id, mi, set_title=False, commit=True)
                else:
                    error_dialog(self.gui, 'Unsupported Format', 'Page count insertion only supports EPUB format.', show=True)

            except Exception as e:
                error_dialog(self.gui, 'Error', f'An error occurred: {e}', show=True)

    def calculate_page_count(self, epub_path):
        # A placeholder for page count logic. Implement the actual page count logic here.
        # This could involve parsing the EPUB content and counting the number of pages.
        return 100  # Replace with actual logic
