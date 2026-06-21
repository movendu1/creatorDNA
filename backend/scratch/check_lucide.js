const lucide = require('lucide-react');
console.log("Has Twitter:", 'Twitter' in lucide);
console.log("Has X:", 'X' in lucide);
console.log("Lucide keys starting with T:", Object.keys(lucide).filter(k => k.startsWith('T')));
