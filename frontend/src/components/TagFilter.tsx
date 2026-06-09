import { useEffect, useRef, useState } from 'react'

interface TagFilterProps {
  title: string
  tags: string[]
  selectedTags: string[]
  onToggle: (tag: string) => void
  onClear: () => void
  variant?: 'technical' | 'intent'
}

export function TagFilter({
  title,
  tags,
  selectedTags,
  onToggle,
  onClear,
  variant = 'technical',
}: TagFilterProps) {
  if (tags.length === 0) {
    return null
  }

  const [isOpen, setIsOpen] = useState(false)
  const rootRef = useRef<HTMLElement | null>(null)

  useEffect(() => {
    function handleOutsideClick(event: MouseEvent) {
      if (!rootRef.current?.contains(event.target as Node)) {
        setIsOpen(false)
      }
    }

    document.addEventListener('mousedown', handleOutsideClick)
    return () => document.removeEventListener('mousedown', handleOutsideClick)
  }, [])

  return (
    <section className="filter-panel" ref={rootRef}>
      <div className="filter-panel__header">
        <h3>{title}</h3>
      </div>

      <div className="filter-dropdown">
        <button
          type="button"
          className={isOpen ? 'filter-dropdown__trigger filter-dropdown__trigger--open' : 'filter-dropdown__trigger'}
          onClick={() => setIsOpen((current) => !current)}
          aria-expanded={isOpen}
        >
          <span>
            {selectedTags.length > 0
              ? `${selectedTags.length} selected`
              : 'Select tags'}
          </span>
          <span className="filter-dropdown__caret">{isOpen ? '−' : '+'}</span>
        </button>

        {isOpen ? (
          <div className="filter-dropdown__menu">
            {tags.map((tag) => {
              const isSelected = selectedTags.includes(tag)

              return (
                <label
                  key={tag}
                  className={
                    isSelected
                      ? `filter-option filter-option--${variant} filter-option--selected`
                      : `filter-option filter-option--${variant}`
                  }
                >
                  <input
                    type="checkbox"
                    checked={isSelected}
                    onChange={() => onToggle(tag)}
                  />
                  <span>{tag}</span>
                </label>
              )
            })}
          </div>
        ) : null}
      </div>

      <div className="filter-selection-row">
        {selectedTags.length > 0 ? (
          <button type="button" className="filter-clear" onClick={onClear}>
            Clear
          </button>
        ) : (
          <span className="filter-selection-row__empty">No filters selected</span>
        )}

        {selectedTags.map((tag) => (
          <span key={tag} className={`filter-selection-pill filter-selection-pill--${variant}`}>
            {tag}
          </span>
        ))}
      </div>
    </section>
  )
}
