/**
 * Lightweight JavaScript / TypeScript AST Extractor
 * Accepts JS/TS code via stdin or file argument and outputs structured JSON elements.
 */
const fs = require('fs');

function parseJsTs(filePath) {
  const code = fs.readFileSync(filePath, 'utf8');
  const lines = code.split('\n');

  const elements = [];
  const imports = [];

  // Match import statements (ES6 & CJS)
  const importRegex = /import\s+(?:([\w${}\s,*]+)\s+from\s+)?['"]([^'"]+)['"]|const\s+([\w${}\s,*]+)\s*=\s*require\(['"]([^'"]+)['"]\)/g;
  let match;
  while ((match = importRegex.exec(code)) !== null) {
    const moduleName = match[2] || match[4] || '';
    const importedNames = (match[1] || match[3] || '').trim().replace(/[{}]/g, '').split(',').map(s => s.trim()).filter(Boolean);
    imports.push({
      module: moduleName,
      imported_names: importedNames,
      alias: null
    });
  }

  // Parse structural scopes (class, function, arrow function, method)
  const linesArr = lines;
  let currentClass = null;

  linesArr.forEach((line, index) => {
    const lineNum = index + 1;
    const trimmed = line.trim();

    // Class definition
    const classMatch = trimmed.match(/^(?:export\s+)?(?:default\s+)?class\s+([A-Za-z0-9_]+)(?:\s+extends\s+([A-Za-z0-9_]+))?/);
    if (classMatch) {
      currentClass = classMatch[1];
      elements.push({
        name: classMatch[1],
        element_type: 'class',
        line_start: lineNum,
        line_end: estimateEndLine(linesArr, index),
        docstring: extractJsDoc(linesArr, index),
        parameters: classMatch[2] ? [classMatch[2]] : [],
        returns: null,
        parent: null,
        metadata: { extends: classMatch[2] || null }
      });
      return;
    }

    // Function definition
    const funcMatch = trimmed.match(/^(?:export\s+)?(?:default\s+)?(?:async\s+)?function\s+([A-Za-z0-9_]+)\s*\(([^)]*)\)/);
    if (funcMatch) {
      const params = funcMatch[2].split(',').map(p => p.trim().split(':')[0].trim()).filter(Boolean);
      elements.push({
        name: funcMatch[1],
        element_type: currentClass ? 'method' : 'function',
        line_start: lineNum,
        line_end: estimateEndLine(linesArr, index),
        docstring: extractJsDoc(linesArr, index),
        parameters: params,
        returns: null,
        parent: currentClass,
        metadata: { is_async: trimmed.includes('async') }
      });
      return;
    }

    // Const / let arrow function or function expression
    const arrowMatch = trimmed.match(/^(?:export\s+)?(?:const|let|var)\s+([A-Za-z0-9_]+)\s*=\s*(?:async\s*)?\(([^)]*)\)\s*=>/);
    if (arrowMatch) {
      const params = arrowMatch[2].split(',').map(p => p.trim().split(':')[0].trim()).filter(Boolean);
      elements.push({
        name: arrowMatch[1],
        element_type: 'function',
        line_start: lineNum,
        line_end: estimateEndLine(linesArr, index),
        docstring: extractJsDoc(linesArr, index),
        parameters: params,
        returns: null,
        parent: currentClass,
        metadata: { is_arrow: true }
      });
      return;
    }

    // Class Method: name(params): returnType {
    const tsMethodRegex = /^(?:public|private|protected|static|override|readonly|\s)*(?:async\s+)?(?:get\s+|set\s+)?([A-Za-z0-9_]+)\s*\(([^)]*)\)(?:\s*:\s*[^{]+)?\s*\{/;
    if (currentClass && tsMethodRegex.test(trimmed)) {
      const methodMatch = trimmed.match(tsMethodRegex);
      if (methodMatch && methodMatch[1] !== 'if' && methodMatch[1] !== 'for' && methodMatch[1] !== 'while' && methodMatch[1] !== 'switch' && methodMatch[1] !== 'constructor') {
        const params = methodMatch[2].split(',').map(p => p.trim().split(':')[0].trim()).filter(Boolean);
        elements.push({
          name: methodMatch[1],
          element_type: 'method',
          line_start: lineNum,
          line_end: estimateEndLine(linesArr, index),
          docstring: extractJsDoc(linesArr, index),
          parameters: params,
          returns: null,
          parent: currentClass,
          metadata: { is_async: trimmed.includes('async') }
        });
      }
    }
  });

  return {
    file_path: filePath,
    language: 'javascript',
    elements,
    imports,
    syntax_valid: true
  };
}

function estimateEndLine(lines, startIndex) {
  let openBraces = 0;
  let foundBrace = false;
  for (let i = startIndex; i < lines.length; i++) {
    const line = lines[i];
    for (let char of line) {
      if (char === '{') {
        openBraces++;
        foundBrace = true;
      } else if (char === '}') {
        openBraces--;
      }
    }
    if (foundBrace && openBraces <= 0) {
      return i + 1;
    }
  }
  return Math.min(lines.length, startIndex + 20);
}

function extractJsDoc(lines, index) {
  if (index === 0) return null;
  let docLines = [];
  let i = index - 1;
  while (i >= 0) {
    const trimmed = lines[i].trim();
    if (trimmed.endsWith('*/')) {
      docLines.unshift(trimmed);
      while (i >= 0) {
        const prev = lines[i].trim();
        if (prev.startsWith('/**') || prev.startsWith('/*')) {
          docLines.unshift(prev);
          break;
        }
        i--;
      }
      break;
    } else if (trimmed.startsWith('//')) {
      docLines.unshift(trimmed.replace('//', '').trim());
      i--;
    } else {
      break;
    }
  }
  return docLines.length ? docLines.join('\n') : null;
}

if (process.argv[2]) {
  try {
    const res = parseJsTs(process.argv[2]);
    console.log(JSON.stringify(res, null, 2));
  } catch (err) {
    console.log(JSON.stringify({ syntax_valid: false, error_message: err.message }));
  }
}
