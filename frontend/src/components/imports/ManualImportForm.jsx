import { useState } from 'react'
import { Plus } from 'lucide-react'

const emptyForm = {
  text: '',
  author: '',
  source_title: '',
  source_type: 'manual',
  context: '',
  tags: '',
}

export default function ManualImportForm({ onSubmit }) {
  const [form, setForm] = useState(emptyForm)

  function updateField(field, value) {
    setForm((current) => ({ ...current, [field]: value }))
  }

  function handleSubmit(event) {
    event.preventDefault()
    if (!form.text.trim()) return
    onSubmit({
      ...form,
      tags: form.tags
        .split(',')
        .map((tag) => tag.trim())
        .filter(Boolean),
    })
    setForm(emptyForm)
  }

  return (
    <form className="panel form-panel" onSubmit={handleSubmit}>
      <div className="section-head compact">
        <div>
          <p className="eyebrow">手动导入</p>
          <h3>先把稳定的本地语料库做厚</h3>
        </div>
      </div>

      <textarea
        value={form.text}
        onChange={(event) => updateField('text', event.target.value)}
        placeholder="输入一句你想保留的金句"
      />

      <div className="grid-two">
        <input value={form.author} onChange={(event) => updateField('author', event.target.value)} placeholder="作者" />
        <input
          value={form.source_title}
          onChange={(event) => updateField('source_title', event.target.value)}
          placeholder="来源书名 / 作品名"
        />
      </div>

      <textarea
        value={form.context}
        onChange={(event) => updateField('context', event.target.value)}
        placeholder="这句更适合什么聊天场景"
      />

      <input
        value={form.tags}
        onChange={(event) => updateField('tags', event.target.value)}
        placeholder="标签，逗号分隔"
      />

      <button className="primary-button" type="submit">
        <Plus size={16} />
        <span>写入本地金句库</span>
      </button>
    </form>
  )
}
