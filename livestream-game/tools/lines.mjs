import { allLines } from '../public/story.js';
console.log(JSON.stringify(allLines().map(([id, who, text, say]) => ({ id, who, say: say || text }))));
