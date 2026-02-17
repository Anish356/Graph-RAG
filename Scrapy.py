import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
def html_to_markdown(url):
    def parse_table(table):
        rows = table.find_all('tr')
        if not rows:
            return ''
        markdown = ''
        headers = rows[0].find_all(['th', 'td'])
        header_line = '| ' + ' | '.join(cell.get_text(strip=True) for cell in headers) + ' |'
        separator_line = '| ' + ' | '.join(['---'] * len(headers)) + ' |'
        markdown += header_line + '\n' + separator_line + '\n'

        for row in rows[1:]:
            cols = row.find_all(['th', 'td'])
            row_line = '| ' + ' | '.join(cell.get_text(strip=True) for cell in cols) + ' |'
            markdown += row_line + '\n'
        return markdown

    try:
        response = requests.get(url)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        markdown = ""

        for element in soup.body.descendants:
            if element.name and element.name.startswith('h') and element.name[1:].isdigit():
                level = int(element.name[1:])
                markdown += f"\n{'#' * level} {element.get_text(strip=True)}\n"
            elif element.name == 'p':
                text = element.get_text(strip=True)
                if text:
                    markdown += f"\n{text}\n"
            elif element.name == 'a' and element.has_attr('href'):
                link_text = element.get_text(strip=True)
                href = urljoin(url, element['href'])  # resolve relative link
                markdown += f"[{link_text}]({href}) "
            elif element.name == 'img' and element.has_attr('src'):
                alt = element.get('alt', '')
                src = urljoin(url, element['src'])  # resolve relative image
                markdown += f"\n![{alt}]({src})\n"
            elif element.name == 'table':
                markdown += '\n' + parse_table(element) + '\n'

        return markdown.strip()

    except Exception as e:
        return f"Error: {e}"

# Example usage
# url = r"https://confluence.opentext.com/display/EMS/DCTMSig+Leaves+Plan"
# md_content = html_to_markdown(url)
# print(md_content)
