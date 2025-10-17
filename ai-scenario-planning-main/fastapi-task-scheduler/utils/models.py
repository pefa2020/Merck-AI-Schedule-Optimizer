class ListNode:
    def __init__(self, component_id=None, task_name=None, start=None, finish=None,
                 actual_start=None, actual_finish=None, predecessors=None,
                 successors=None, next=None, prev=None):
        self.prev = prev
        self.next = next
        self.component_id = component_id
        self.task_name = task_name
        self.start = start
        self.finish = finish
        self.actual_start = actual_start
        self.actual_finish = actual_finish
        self.predecessors = predecessors
        self.successors = successors
