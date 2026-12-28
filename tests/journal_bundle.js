'use strict';
// Share the production Atlas modules across the DOM fakes.
const fs = require('node:fs');
module.exports = ['sky', 'profiles', 'tasks', 'frontier', 'community', 'journal']
  .map(file => fs.readFileSync(`docs/site/journal/${file}.js`, 'utf8'))
  .join('\n');
