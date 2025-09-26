// Pseudo-code skeleton
const vscode = require('vscode'); const fetch = require('node-fetch');
function activate(context){
  let disposable = vscode.commands.registerCommand('infinity.copilot', async function (){
    const editor = vscode.window.activeTextEditor; if(!editor) return;
    const text = editor.document.getText();
    const resp = await fetch('http://localhost:8000/api/copilot/suggest',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({code:text,language:editor.document.languageId})});
    const j = await resp.json();
    vscode.window.showInformationMessage('Suggestion: ' + (j.suggestion||'None'));
  });
  context.subscriptions.push(disposable);
}
exports.activate = activate;