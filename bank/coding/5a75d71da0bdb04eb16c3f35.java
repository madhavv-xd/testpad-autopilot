class PQueueLL
{
    public QueueNode front, rear;

    public void EnQueue(int data, int priority)
    {
        QueueNode node = new QueueNode(data, priority);
        if (front == null || priority < front.priority) {
            node.next = front;
            front = node;
            if (rear == null) rear = node;
            return;
        }
        QueueNode cur = front;
        while (cur.next != null && cur.next.priority <= priority) cur = cur.next;
        node.next = cur.next;
        cur.next = node;
        if (node.next == null) rear = node;
    }

    public int DeQueue()
    {
        if (front == null) return -1;
        int data = front.data;
        front = front.next;
        if (front == null) rear = null;
        return data;
    }
}
