package dev.nugdev.calendarbe.domain.event

import dev.nugdev.calendarbe.model.BaseEntity
import jakarta.persistence.Entity
import jakarta.persistence.EntityListeners
import org.springframework.data.jpa.domain.support.AuditingEntityListener
import java.time.LocalDateTime

@Entity
@EntityListeners(AuditingEntityListener::class)
class Event(
    id: Long,
    val name: String,
    val description: String,
    val triggerDate: LocalDateTime,
) : BaseEntity(id = id)
