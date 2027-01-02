import pytest

from fun_sentence_splitter.sentence_splitter import Sentence, SentenceSplitter, init


@pytest.fixture(scope="module")
def cut() -> SentenceSplitter:
    return init(spacy_model="de_core_news_sm")


def test_should_split_text_into_2_sentences(cut: SentenceSplitter) -> None:
    text = "Das ist ein Test. Das ist ein weiterer Test."
    actual_sentences = list(cut(text))
    expected_sentences = [
        Sentence(
            text="Das ist ein Test.",
            span=(0, 17),
        ),
        Sentence(
            text="Das ist ein weiterer Test.",
            span=(18, 44),
        ),
    ]

    assert actual_sentences == expected_sentences


def test_should_trim_left_whitespace(cut: SentenceSplitter) -> None:
    texts = [
        "Dies ist ein Satz ohne führende Leerzeichen.",  # len: 44)
        " Dies ist ein Satz mit einem führenden Leerzeichen.",  # len: 51)
        "  Dies ist ein Satz mit zwei führenden Leerzeichen.",  # len: 51)
        "   Dies ist ein Satz mit drei führenden Leerzeichen.",  # len: 52)
        "    Dies ist ein Satz mit vier führenden Leerzeichen.",  # len: 53)
    ]
    actual_sentences = [cut(text) for text in texts]
    expected_sentences = [
        [Sentence(text="Dies ist ein Satz ohne führende Leerzeichen.", span=(0, 44))],
        [Sentence(text="Dies ist ein Satz mit einem führenden Leerzeichen.", span=(1, 51))],
        [Sentence(text="Dies ist ein Satz mit zwei führenden Leerzeichen.", span=(2, 51))],
        [Sentence(text="Dies ist ein Satz mit drei führenden Leerzeichen.", span=(3, 52))],
        [Sentence(text="Dies ist ein Satz mit vier führenden Leerzeichen.", span=(4, 53))],
    ]
    assert actual_sentences == expected_sentences


def test_should_trim_right_whitespace(cut: SentenceSplitter) -> None:
    texts = [
        "Dies ist ein Satz ohne nachfolgendes Leerzeichen.",  # len: 49
        "Dies ist ein Satz mit einem nachfolgenden Leerzeichen. ",  # len: 54
        "Dies ist ein Satz mit zwei nachfolgenden Leerzeichen.  ",  # len: 53
        "Dies ist ein Satz mit drei nachfolgenden Leerzeichen.   ",  # len: 53
        "Dies ist ein Satz mit vier nachfolgenden Leerzeichen.    ",  # len: 53
    ]
    actual_sentences = [cut(text) for text in texts]
    expected_sentences = [
        [Sentence(text="Dies ist ein Satz ohne nachfolgendes Leerzeichen.", span=(0, 49))],
        [Sentence(text="Dies ist ein Satz mit einem nachfolgenden Leerzeichen.", span=(0, 54))],
        [Sentence(text="Dies ist ein Satz mit zwei nachfolgenden Leerzeichen.", span=(0, 53))],
        [Sentence(text="Dies ist ein Satz mit drei nachfolgenden Leerzeichen.", span=(0, 53))],
        [Sentence(text="Dies ist ein Satz mit vier nachfolgenden Leerzeichen.", span=(0, 53))],
    ]
    assert actual_sentences == expected_sentences


def test_should_trim_surrounding_whitespace(cut: SentenceSplitter) -> None:
    text = (
        "Dies ist ein Satz ohne Leerzeichen zu Beginn und Ende."  # (0, 54)
        " Dies ist ein Satz mit einem Leerzeichen zu Beginn und Ende. "  # (54, 115)
        "  Dies ist ein Satz mit zwei Leerzeichen zu Beginn und Ende.  "  # (115, 177)
        "   Dies ist ein Satz mit drei Leerzeichen zu Beginn und Ende.   "  # (177, 241)
        "    Dies ist ein Satz mit vier Leerzeichen zu Beginn und Ende.    "  # (241, 307)
    )
    actual_sentences = cut(text)
    expected_sentences = [
        Sentence(text="Dies ist ein Satz ohne Leerzeichen zu Beginn und Ende.", span=(0, 54)),
        Sentence(text="Dies ist ein Satz mit einem Leerzeichen zu Beginn und Ende.", span=(55, 114)),
        Sentence(text="Dies ist ein Satz mit zwei Leerzeichen zu Beginn und Ende.", span=(117, 175)),
        Sentence(text="Dies ist ein Satz mit drei Leerzeichen zu Beginn und Ende.", span=(180, 238)),
        Sentence(text="Dies ist ein Satz mit vier Leerzeichen zu Beginn und Ende.", span=(245, 303)),
    ]
    assert actual_sentences == expected_sentences


def test_should_not_change_cached_result_when_caller_changes_the_list(cut: SentenceSplitter) -> None:
    text = "Dieser Satz wird zweimal geteilt."
    cut(text).clear()

    assert cut(text) == [Sentence(text=text, span=(0, 33))]


def test_should_always_split_on_line_breaks() -> None:
    cut = init(spacy_model="de_core_news_sm", always_split_on_line_breaks=True)
    text = "Erste Zeile ohne Punkt\n\n  Das ist ein Satz. Das ist noch ein Satz.\r\nLetzte Zeile"

    assert cut(text) == [
        Sentence(text="Erste Zeile ohne Punkt", span=(0, 22)),
        Sentence(text="Das ist ein Satz.", span=(26, 43)),
        Sentence(text="Das ist noch ein Satz.", span=(44, 66)),
        Sentence(text="Letzte Zeile", span=(68, 80)),
    ]


def test_should_keep_lines_below_max_len_as_one_sentence() -> None:
    line = "Das ist ein Satz. Das ist noch ein Satz."  # len: 40
    text = f"{line}\n{line}"

    below = init(spacy_model="de_core_news_sm", always_split_on_line_breaks=True, max_len_before_split=42)
    assert [sentence.span for sentence in below(text)] == [(0, 40), (41, 81)]

    # the line break counts: the first line has 41 characters and is split, the last one has 40 and is not
    at_limit = init(spacy_model="de_core_news_sm", always_split_on_line_breaks=True, max_len_before_split=41)
    assert [sentence.span for sentence in at_limit(text)] == [(0, 17), (18, 40), (41, 81)]


def test_should_reject_max_len_without_line_breaks() -> None:
    with pytest.raises(ValueError, match="max_len_before_split"):
        init(spacy_model="de_core_news_sm", max_len_before_split=100)


def test_should_not_split_after_abbreviation() -> None:
    text = "Gelenke bds. Unauffällig."

    without = init(spacy_model="de_core_news_sm")
    assert [sentence.text for sentence in without(text)] == ["Gelenke bds.", "Unauffällig."]

    with_abbreviation = init(spacy_model="de_core_news_sm", abbreviations=["bds."])
    assert [sentence.text for sentence in with_abbreviation(text)] == [text]
