// utils/Trie.js

export class TrieNode {
  constructor() {
    this.children = {};
    this.isEndOfWord = false;
  }
}

export class Trie {
  constructor() {
    this.root = new TrieNode();
  }

  insert(word) {
    let current = this.root;
    for (const char of word.toLowerCase()) {
      if (!current.children[char]) {
        current.children[char] = new TrieNode();
      }
      current = current.children[char];
    }
    current.isEndOfWord = true;
  }

  /**
   * Returns up to `maxSuggestions` words from the trie
   * that match the given prefix (exact prefix search).
   */
  getWordsForPrefix(prefix, maxSuggestions = 10) {
    const results = [];
    const lowerPrefix = prefix.toLowerCase();
    let current = this.root;

    // Traverse to the end of the prefix
    for (const char of lowerPrefix) {
      if (!current.children[char]) {
        return results; // no matches at all
      }
      current = current.children[char];
    }

    // DFS from this node to find completions
    const dfs = (node, path) => {
      if (results.length >= maxSuggestions) return;
      if (node.isEndOfWord) {
        results.push(path);
      }
      for (const childChar in node.children) {
        dfs(node.children[childChar], path + childChar);
      }
    };

    dfs(current, lowerPrefix);
    return results;
  }

  /**
   * Gather ALL words in the trie for Fuzzy search.
   */
  getAllWords() {
    const results = [];

    const dfs = (node, path) => {
      if (node.isEndOfWord) {
        results.push(path);
      }
      for (const childChar in node.children) {
        dfs(node.children[childChar], path + childChar);
      }
    };

    dfs(this.root, '');
    return results;
  }

  /**
   * Fuzzy search: Return up to `maxSuggestions` words whose
   * Levenshtein distance from `prefix` is <= `maxDistance`.
   */
  getFuzzyWordsForPrefix(prefix, maxDistance = 2, maxSuggestions = 10) {
    const lowerPrefix = prefix.toLowerCase();
    const allWords = this.getAllWords(); // get every word in the trie

    // Compute Levenshtein distance for each word
    const scored = allWords.map(word => {
      const distance = computeLevenshteinDistance(lowerPrefix, word);
      return { word, distance };
    });

    // Filter, sort by distance, then by alphabetical, then limit
    const filtered = scored
      .filter(item => item.distance <= maxDistance)
      .sort((a, b) => {
        // Primary sort: distance ascending
        if (a.distance !== b.distance) {
          return a.distance - b.distance;
        }
        // Secondary sort: alphabetical
        return a.word.localeCompare(b.word);
      })
      .slice(0, maxSuggestions);

    // Return just the words
    return filtered.map(item => item.word);
  }
}

/**
 * dynamic programming approach to compute
 * the Levenshtein distance between two strings.
 */
function computeLevenshteinDistance(a, b) {
  const dp = Array(a.length + 1)
    .fill(null)
    .map(() => Array(b.length + 1).fill(0));

  // Base case: distance to empty string
  for (let i = 0; i <= a.length; i++) {
    dp[i][0] = i;
  }
  for (let j = 0; j <= b.length; j++) {
    dp[0][j] = j;
  }

  // Fill dp table
  for (let i = 1; i <= a.length; i++) {
    for (let j = 1; j <= b.length; j++) {
      const cost = a[i - 1] === b[j - 1] ? 0 : 1;

      dp[i][j] = Math.min(
        dp[i - 1][j] + 1,     // Deletion
        dp[i][j - 1] + 1,     // Insertion
        dp[i - 1][j - 1] + cost  // Substitution
      );
    }
  }

  return dp[a.length][b.length];
}
