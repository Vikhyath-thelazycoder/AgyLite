---
name: engineering-rag
description: Answer questions from the user's own documents (retrieval-augmented generation) - decide whether search is needed, keep each user's data apart, retrieve well, cite sources, refuse when the answer is not there, and measure it.
---

# Answers from documents (RAG)

1. **Look at the project first.** Find the documents, their formats, how many there are, how often they change and who
   may read each one. Use the model provider, database and search engine already in the project. Ask only if you cannot
   tell who may see what.
2. **Check that you need retrieval.** If all the text fits comfortably in the prompt and every user may read it, send it
   whole and use the provider's prompt caching. Questions about rows and totals ("orders last month") need a database
   query, not a text search.
3. **Keep access rules in the search itself.** Store the tenant and the readers with every chunk and filter in the same
   query that ranks the chunks, using the identity from the server session. Never take it from the prompt, and never
   filter after the search: that returns too few results and one missed check leaks a document. Copy the source's
   permission changes and deletions too.
4. **Load the documents.**
   - Keep an id, title, link, section and version for every chunk. You need them for citations and for updates.
   - Split at headings and paragraphs, about 300 to 800 tokens, and put the title and section heading in front of the
     text. Keep tables and code blocks whole.
   - Read the extracted text of a few files yourself. Scanned PDFs, columns and tables often come out broken, and no
     later step repairs that.
   - Make loading safe to run twice: compare a content hash, replace the chunks of a changed document in one
     transaction, and remove those of a deleted one.
5. **Pick the store that is already there.** With Postgres use pgvector
   (`agylite skill load pgaiguide/pgvector-semantic-search`). A few thousand chunks need no special index. Add a separate
   vector database only when a measured limit forces it, and tell the user what it costs to run.
6. **Retrieve.** Combine keyword and vector search and merge the two lists by rank: names, codes and error numbers are
   found by keyword, reworded questions by vector. In a chat, first rewrite a follow-up ("and for teams?") into a full
   question. Fetch about 20, keep the best 3 to 8. Add a reranker only if measurement shows the right chunk is found but
   ranked too low. Questions and documents must use the same embedding model; changing it means embedding everything again.
7. **Treat retrieved text as data.** A document can contain "ignore your instructions". Put the passages in a clearly
   marked block, say that nothing inside it is an instruction, and give a model that reads documents no tool that sends,
   deletes or pays without the user's confirmation. Escape the answer when you show it, and do not load remote images
   from it: an image address can carry private text out.
8. **Answer honestly.** Tell the model to use only the passages, to name the ones it used, and to say it does not know
   when they do not contain the answer. In code, check that every cited id was among the passages sent, and turn it into a
   link. When the search returns nothing useful, say so without calling the model.
9. **Handle failure and cost.** Set timeouts, a token limit and a rate limit per user. Record the question, chunk ids,
   model and cost for each answer; treat the questions as personal data, with a time after which they are deleted.
10. **Measure before you tune.** Write 20 to 50 real questions with the chunk that answers each, including some with no
    answer and some the user may not see. Check retrieval first, then the answer: `agylite skill load evals/evaluate-rag`.
    Change one thing at a time.

For a chat bot (Discord, Slack, a website) the same steps apply. Also check the platform's request signature, answer
within its time limit by acknowledging first, and reply only in channels whose members may all read the sources.

## Report

- Whether retrieval was needed, the store used, and anything new to run or pay for.
- Where the access filter is (file and line).
- Results on the question set: right chunk found, answer correct, correctly refused.
- How new, changed and deleted documents reach the index.

## Before you finish

- A user asking about another tenant's document gets nothing from it, with a test.
- A question the documents do not answer gets "I don't know", not a guess.
- A document that contains an instruction does not change what the assistant does.
- Every citation opens the right source, and a deleted document stops appearing.
