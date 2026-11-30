import json
import pytest
from ml.track_b.train import examples


class TinyChatTokenizer:
    def apply_chat_template(self, messages, tokenize, add_generation_prompt):
        return [1, 2, 3] if add_generation_prompt else [1, 2, 3, 4, 5, 6]


def dataset(tmp_path, reviewed=True):
    path = tmp_path / 'rows.jsonl'
    row = {'id': 'boundary-case', 'reviewed': reviewed, 'messages': [
        {'role': 'user', 'content': 'Question'},
        {'role': 'assistant', 'content': 'Complete answer'}]}
    path.write_text(json.dumps(row) + '\n', encoding='utf-8')
    return path


def test_context_overflow_rejects_partial_answer(tmp_path):
    path = dataset(tmp_path)
    with pytest.raises(ValueError, match='boundary-case: 6 tokens exceed context 5'):
        examples(path, TinyChatTokenizer(), 5)
    assert examples(path, TinyChatTokenizer(), 6)[0]['labels'] == [-100, -100, -100, 4, 5, 6]


def test_unreviewed_data_cannot_enter_training(tmp_path):
    with pytest.raises(ValueError, match='Only reviewed examples'):
        examples(dataset(tmp_path, reviewed=False), TinyChatTokenizer(), 6)
