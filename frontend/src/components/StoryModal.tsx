import type { StoryDetail } from '../api/stories'
import { useStory } from '../hooks/useStory'
import { TagBadge } from './TagBadge'

interface StoryModalProps {
  storyId: number | null
  onClose: () => void
}

export function StoryModal({ storyId, onClose }: StoryModalProps) {
  const { data, isLoading, isError, error } = useStory(storyId)

  if (storyId === null) {
    return null
  }

  return (
    <div className="modal-overlay" onClick={onClose} role="presentation">
      <section
        className="story-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="story-modal-title"
        onClick={(event) => event.stopPropagation()}
      >
        <div className="story-modal__header">
          <p className="section-label">Story details</p>
          <button type="button" className="modal-close" onClick={onClose} aria-label="Close story details">
            Close
          </button>
        </div>

        {isLoading ? (
          <div className="status-panel">
            <p>Loading story details...</p>
          </div>
        ) : null}

        {isError ? (
          <div className="status-panel status-panel--error">
            <p>{error instanceof Error ? error.message : 'Failed to load story details.'}</p>
            <button type="button" className="status-action" onClick={onClose}>
              Return to story list
            </button>
          </div>
        ) : null}

        {!isLoading && !isError && data ? <StoryModalContent story={data} /> : null}
      </section>
    </div>
  )
}

function StoryModalContent({ story }: { story: StoryDetail }) {
  return (
    <div className="story-modal__content">
      <div className="story-card__topline">
        <span>{story.by}</span>
        <span>{story.score} points</span>
        <span>{story.descendants} comments</span>
      </div>

      <h2 id="story-modal-title" className="story-modal__title">
        {story.title}
      </h2>

      <div className="story-modal__actions">
        {story.url ? (
          <a href={story.url} target="_blank" rel="noreferrer" className="story-link-button">
            Open original story
          </a>
        ) : null}
      </div>

      {story.text ? <p className="story-modal__text">{story.text}</p> : null}

      <div className="story-card__tags">
        {story.tags.map((tag) => (
          <TagBadge key={`modal-tech-${story.id}-${tag}`} label={tag} variant="technical" />
        ))}
        {story.intentTags.map((tag) => (
          <TagBadge key={`modal-intent-${story.id}-${tag}`} label={tag} variant="intent" />
        ))}
      </div>

      <section className="summary-panel">
        <p className="section-label">AI summary</p>
        {story.summary ? (
          <p className="summary-panel__text">{story.summary}</p>
        ) : (
          <p className="summary-panel__empty">
            No AI summary is available for this story yet.
          </p>
        )}
      </section>
    </div>
  )
}
