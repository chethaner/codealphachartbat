"""Standard-library TF-IDF and cosine similarity for FAQ matching."""
import math
import re
import unicodedata
from collections import Counter

# English stop words from the Glasgow Information Retrieval Group, as used
# by scikit-learn. Keep the number and question words used by the FAQs.
STOP_WORDS = frozenset("""
a about above across after afterwards again against all almost
alone along already also although always am among amongst amoungst
amount an and another any anyhow anyone anything anyway anywhere
are around as at back be became because become becomes
becoming been before beforehand behind being below beside besides between
beyond bill both bottom but by call can cannot cant
co con could couldnt cry de describe detail do done
down due during each eg eight either eleven else elsewhere
empty enough etc even ever every everyone everything everywhere except
few fifteen fifty fill find fire first five for former
formerly forty found four from front full further get give
go had has hasnt have he hence her here hereafter
hereby herein hereupon hers herself him himself his how however
hundred i ie if in inc indeed interest into is
it its itself keep last latter latterly least less ltd
made many may me meanwhile might mill mine more moreover
most mostly move much must my myself name namely neither
never nevertheless next nine no nobody none noone nor not
nothing now nowhere of off often on once one only
onto or other others otherwise our ours ourselves out over
own part per perhaps please put rather re same see
seem seemed seeming seems serious several she should show side
since sincere six sixty so some somehow someone something sometime
sometimes somewhere still such system take ten than that the
their them themselves then thence there thereafter thereby therefore therein
thereupon these they thick thin third this those though three
through throughout thru thus to together too top toward towards
twelve twenty two un under until up upon us very
via was we well were what whatever when whence whenever
where whereafter whereas whereby wherein whereupon wherever whether which while
whither who whoever whole whom whose why will with within
without would yet you your yours yourself yourselves
""".split()) - {"one", "two", "three", "four", "many", "where", "when"}


def term_counts(text):
    normalized = unicodedata.normalize("NFKD", text.lower())
    normalized = "".join(char for char in normalized if not unicodedata.combining(char))
    words = [word for word in re.findall(r"\b\w+\b", normalized) if word not in STOP_WORDS]
    counts = Counter(words)
    counts.update(f"{first} {second}" for first, second in zip(words, words[1:]))
    return counts


def build_scorer(documents):
    counts_by_document = [term_counts(document) for document in documents]
    document_frequencies = Counter(term for counts in counts_by_document for term in counts)
    weights = {
        term: math.log((1 + len(documents)) / (1 + frequency)) + 1
        for term, frequency in document_frequencies.items()
    }

    def vector(counts):
        weighted = {term: count * weights[term] for term, count in counts.items() if term in weights}
        norm = math.sqrt(sum(value * value for value in weighted.values()))
        return {term: value / norm for term, value in weighted.items()}

    document_vectors = [vector(counts) for counts in counts_by_document]

    def score(question):
        query = vector(term_counts(question))
        return [
            sum(value * document.get(term, 0) for term, value in query.items())
            for document in document_vectors
        ]

    return score
