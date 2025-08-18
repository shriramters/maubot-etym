import lzma
import sys
import importlib.resources
from collections import defaultdict
from functools import cmp_to_key

from maubot import Plugin, MessageEvent
from maubot.handlers import command

# Core Etymology Engine Classes
class Word:
    __slots__ = ['language', 'word']
    def __init__(self, language, word):
        self.language = language
        self.word = word
    def __hash__(self):
        return hash((self.language, self.word))
    def __eq__(self, other):
        return isinstance(other, Word) and self.language == other.language and self.word == other.word
    def __repr__(self):
        return f"{self.word} ({self.language})"

class Node:
    __slots__ = ['word', 'etymology']
    def __init__(self, word):
        self.word = word
        self.etymology = []
    def __repr__(self):
        return f"Node({self.word})"

class Ety:
    def __init__(self, logger):
        self.log = logger
        self.edges = defaultdict(list)
        self.relation_whitelist = {
            "rel:etymology", "rel:is_derived_from", "rel:inherited", "rel:borrowed",
            "rel:derived", "rel:prefix", "rel:suffix", "rel:component",
        }

    def load_data(self):
        """
        Loads and parses the etymological data from the packaged .tsv.xz file.
        """
        self.log.info("Starting to load etymology data from package...")
        try:
            # Use importlib.resources to open the file from within the maubot package.
            with importlib.resources.files('etym').joinpath('etymwn.tsv.xz').open('rb') as compressed_file:
                with lzma.open(compressed_file, mode="rt", encoding="utf-8") as f:
                    for line in f:
                        try:
                            from_str, rel_str, to_str = line.strip().split('\t')
                        except ValueError:
                            continue
                        if rel_str not in self.relation_whitelist:
                            continue
                        try:
                            from_lang, from_word = from_str.split(':', 1)
                            to_lang, to_word = to_str.split(':', 1)
                        except ValueError:
                            continue
                        from_word_obj = Word(language=from_lang, word=from_word.strip())
                        to_word_obj = Word(language=to_lang, word=to_word.strip())
                        self.edges[from_word_obj].append(to_word_obj)
            self.log.info(f"Successfully loaded {len(self.edges)} words into the etymology graph.")
        except FileNotFoundError:
            self.log.error("etymwn.tsv.xz not found inside the plugin package! The build is broken.")
        except Exception as e:
            self.log.error(f"An unexpected error occurred while loading the data: {e}", exc_info=True)

    def lookup(self, word: Word):
        node = Node(word)
        if word in self.edges:
            etym_words = self.edges[word]
            for etym_word in etym_words:
                child_node = self.lookup(etym_word)
                node.etymology.append(child_node)
        node.etymology.sort(key=cmp_to_key(self._compare_nodes))
        return node

    @staticmethod
    def _compare_nodes(node_a: Node, node_b: Node):
        word_a, word_b = node_a.word.word, node_b.word.word
        a_is_suffix = word_a.startswith('-')
        b_is_suffix = word_b.startswith('-')
        a_is_prefix = word_a.endswith('-')
        b_is_prefix = word_b.endswith('-')
        if a_is_prefix and not b_is_prefix: return -1
        if not a_is_prefix and b_is_prefix: return 1
        if a_is_suffix and not b_is_suffix: return 1
        if not a_is_suffix and b_is_suffix: return -1
        if word_a < word_b: return -1
        if word_a > word_b: return 1
        return 0

def format_tree(node: Node, indent="", is_root=True, is_last_child=True):
    """
    Recursively formats the Node tree for printing as plain text.
    """
    output = []
    if not is_root:
        output.append(indent)
        if is_last_child:
            output.append("└── ")
            indent += "    "
        else:
            output.append("├── ")
            indent += "│   "
    output.append(f"{node.word.word} ({node.word.language})")
    for i, child in enumerate(node.etymology):
        output.append("\n")
        child_is_last = (i == len(node.etymology) - 1)
        output.append(format_tree(child, indent, is_root=False, is_last_child=child_is_last))
    return "".join(output)

# Maubot Plugin Class

class EtymBot(Plugin):
    ety_engine: Ety

    async def start(self) -> None:
        """
        Maubot plugin startup method. This is where we'll load the data.
        """
        await super().start()
        self.ety_engine = Ety(self.log)
        self.ety_engine.load_data()

    @command.new(name="etym", help="Look up the etymology of a word.")
    @command.argument("word", pass_raw=True, required=True)
    async def etym_handler(self, evt: MessageEvent, word: str) -> None:
        """
        Handles the !etym command.
        """
        args = word.strip().split()
        if not args:
            await evt.reply("Please provide a word to look up. Usage: `!etym <word> [language_code]`")
            return

        word_to_lookup = args[0]
        lang_code = args[1] if len(args) > 1 else "eng"

        await self.client.set_typing(evt.room_id, True)

        try:
            start_word = Word(language=lang_code, word=word_to_lookup.lower())

            if start_word not in self.ety_engine.edges:
                await evt.reply(f"Sorry, I couldn't find an etymology for '{word_to_lookup}' in language '{lang_code}'.")
                return

            tree_root = self.ety_engine.lookup(start_word)

            # Format the output as a code block for better readability
            formatted_output = format_tree(tree_root)
            await evt.reply(f"```\n{formatted_output}\n```")

        except Exception as e:
            self.log.error(f"Error during etymology lookup: {e}", exc_info=True)
            await evt.reply("An unexpected error occurred while looking up the etymology.")
        finally:
            await self.client.set_typing(evt.room_id, False)
