from dataclasses import dataclass

@dataclass
class SectionContext:
    section: str = None
    sub_section: str = None

    def update_section(self, s: str):
        self.section = s
        self.sub_section = None

    def update_subsection(self, s: str):
        self.sub_section = s

    def clone(self):
        return SectionContext(self.section, self.sub_section)

    def to_content_item(self, para_dict):
        return {
            "type": "paragraph",
            "section": para_dict.get("section") or self.section,
            "sub_section": para_dict.get("sub_section") or self.sub_section,
            "text": para_dict.get("text")
        }
