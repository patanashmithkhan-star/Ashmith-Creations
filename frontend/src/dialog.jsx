import { createContext, useContext, useEffect, useRef, useState } from "react";

const Decisions = createContext(null);

export function useDecision() {
  return useContext(Decisions);
}

function Confirmation({question, onClose}) {
  const dialog = useRef(null);
  useEffect(() => {
    const node = dialog.current;
    node.showModal();
    return () => node.close();
  }, []);
  return <dialog ref={dialog} aria-labelledby="dialog-title" onCancel={e => {e.preventDefault(); onClose(null);}}>
    <h2 id="dialog-title">{question.title}</h2>
    <p>{question.text}</p>
    <div className="row-actions">
      {question.choices.map((option, i) => <button type="button" key={option}
        className={i === question.choices.length - 1 ? "btn primary" : "btn"} onClick={() => onClose(option)}>{option}</button>)}
    </div>
  </dialog>;
}

export function DecisionsProvider({children}) {
  const [question, setQuestion] = useState(null);
  const ask = (title, text, choices) => new Promise(resolve => setQuestion({title, text, choices, resolve}));
  function close(choice) {
    setQuestion(null);
    question.resolve(choice);
  }
  return <Decisions.Provider value={ask}>
    {children}{question && <Confirmation question={question} onClose={close}/>}
  </Decisions.Provider>;
}
