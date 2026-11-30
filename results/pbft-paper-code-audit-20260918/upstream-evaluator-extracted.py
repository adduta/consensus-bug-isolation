def evaluate(messages, predicates_by_type):
    active_predicates_by_type: dict[tuple[type, type], list[PredicateState]] = {}
    all_predicate_states = []  # Keep reference to all predicate states for final output

    for key, pred_list in predicates_by_type.items():
        # Wrap each predicate in a lightweight state tracker (much faster than deepcopy)
        state_wrappers = [PredicateState(pred) for pred in pred_list]
        active_predicates_by_type[key] = state_wrappers
        all_predicate_states.extend(state_wrappers)

    # Deduplicate messages by content, aggregating peer sets
    # Key: message content, Value: set of peers that sent this message
    message_deduplication_map: dict[Proposal | Validation, set] = {}

    for message in messages:
        # If we've seen this message before, merge peer sets
        if message in message_deduplication_map:
            message.peers.update(message_deduplication_map[message])

        # Evaluate predicates on this message paired with all previous messages
        for other_message, peers in message_deduplication_map.items():
            other_message.peers = peers

            # Only evaluate predicates matching the message type pair
            type_key = (type(other_message), type(message))
            if type_key not in active_predicates_by_type:
                continue

            active_predicates = active_predicates_by_type[type_key]

            # Track which predicates to remove (those that become observed_true)
            to_remove = []
            for i, predicate in enumerate(active_predicates):
                if predicate.eval(other_message, message):
                    # Predicate matched, mark for removal from active set
                    to_remove.append(i)

            # Remove matched predicates from active set (iterate backwards to maintain indices)
            for i in reversed(to_remove):
                active_predicates.pop(i)

        # Add this message to deduplication map
        message_deduplication_map.setdefault(message, set())
        message_deduplication_map[message] = message.peers

    return all_predicate_states
