from process_cards.services.file_parser import parse_file


class KnowledgeFileService:
    @staticmethod
    def set_file_metadata(instance):
        instance.file_type = instance.file.name.split(".")[-1].lower()

    @staticmethod
    def parse_and_save(instance):
        instance.parsed_text = parse_file(instance.file.path)
        instance.save(update_fields=["parsed_text", "updated_at", "file_type"])
